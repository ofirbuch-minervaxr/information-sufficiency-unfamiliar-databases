"""More questions that people wrote, from BIRD: some to learn from, some to choose with, some for a new test (round 4).

Usage (from the repository root; the downloads are described in Data/real/README.md):
  python -I -X utf8 Code/top3/real_sets.py --train <folder of the BIRD training databases> --train-questions <bird23-train-filtered jsonl>
                                           --dev <folder of the BIRD dev databases> --dev-questions <BIRD dev json>
Writes Data/real/bird_questions.jsonl (a question per line, with its set) and Data/real/bird_descriptions.json (one text per database).

The three sets never share a database: `bird_train` comes from the training databases of BIRD, `real_val` and `real_test` from
its dev databases, chosen by name before any model saw them. `student_club` stays the test that it was.
A question is taken when its stored query runs quickly and has one clear answer: not empty, not only NULL, no tie at a LIMIT.
"""
import argparse
import random
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "utils"))
sys.path.insert(0, str(HERE.parent / "data"))
import core  # noqa: E402  (first, because it sets the paths of the others)
import common  # noqa: E402
import materialize_db  # noqa: E402
import real_db_to_spec  # noqa: E402
import spec_lib  # noqa: E402

DEV_SETS = {"real_val": ("superhero", "toxicology", "debit_card_specializing"),
            "real_test": ("california_schools", "financial", "formula_1", "thrombosis_prediction")}
PER_DATABASE = {"bird_train": 26, "real_val": 40, "real_test": 50}
MAX_TOKENS = {"bird_train": 3000, "real_val": 8000, "real_test": 8000}      # of the description; longer ones do not fit into the training
MAX_ROWS = 60                                                                # of the right answer


EMAIL = re.compile(r"[\w.+-]+@(?=[\w-]+\.[\w.]+)")
PHONE = re.compile(r"(?<![\d.])((?:\+?\d{1,2}[ .-])?(?:\(\d{3}\) ?|\d{3}[-. ]))\d{3}([-. ])\d{4}(?!\d)")


def no_contacts(text):
    """The sample rows keep their format, but not the e-mail address or the telephone number of a person."""
    return PHONE.sub(r"\g<1>555\g<2>0100", EMAIL.sub("name@", text))


def describe(folder):
    """The description of a database in the format of our own data: tables, columns, keys and three sample rows of each table."""
    name = Path(folder).name
    con = sqlite3.connect(f"file:{(Path(folder) / (name + '.sqlite')).as_posix()}?mode=ro", uri=True)
    con.text_factory = lambda b: b.decode("utf-8", errors="replace")
    docs, tables, keys = real_db_to_spec.description_files(folder), [], []
    names = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'")]
    primary = {t: [c[1] for c in con.execute(f'PRAGMA table_info("{t}")') if c[5]] for t in names}
    for t in names:
        columns = [{"name": c[1], "type": c[2].upper(), "doc": docs.get(f"{t.lower()}.{c[1].strip().lower()}", ""),
                    **({"pk": True} if primary[t] == [c[1]] else {})} for c in con.execute(f'PRAGMA table_info("{t}")')]
        rows = [[v[:60] if isinstance(v, str) else v for v in r] for r in con.execute(f'SELECT * FROM "{t}" LIMIT 3')]
        tables.append({"name": t, "description": "", "columns": columns, "rows": rows})
        for f in con.execute(f'PRAGMA foreign_key_list("{t}")'):
            goal = next((x for x in names if x.lower() == f[2].lower()), None)
            if goal and (f[4] or primary[goal]):
                keys.append([f"{t}.{f[3]}", f"{goal}.{f[4] or primary[goal][0]}"])
    con.close()
    return no_contacts(spec_lib.render_context({"db_id": name, "domain": name.replace("_", " "), "tables": tables, "foreign_keys": sorted(keys)}))


def why_not(con, sql):
    """Why a question cannot be used, or "" when it can."""
    rows, error = spec_lib.run_select(con, sql)
    if error:
        return "slow" if "interrupt" in error else "does not run"
    if core.says_little(rows):
        return "empty, zero or NULL"
    if len(rows) > MAX_ROWS:
        return "a very long answer"
    return "a tie" if core.tie_at_the_limit(con, sql, rows) else ""


def take(name, folder, questions, rng, count):
    """Up to PER_DATABASE questions of one database, in the order of their numbers."""
    con, out = materialize_db.open_readonly(Path(folder) / f"{Path(folder).name}.sqlite"), []
    for q in rng.sample(questions, len(questions)):
        sql = q["SQL"].strip().rstrip(";").strip()
        why = why_not(con, sql)
        count[why or "taken"] += 1
        if not why:
            out.append({"id": f"{q['db_id']}:{q['question_id']}", "set": name, "db_id": q["db_id"], "question": " ".join(q["question"].split()),
                        "hint": " ".join((q.get("evidence") or "").split()).strip(" ;"), "sql": sql, "difficulty": q.get("difficulty", "")})
        if len(out) == PER_DATABASE[name]:
            break
    con.close()
    return sorted(out, key=lambda r: int(r["id"].split(":")[1]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ("train", "train-questions", "dev", "dev-questions"):
        ap.add_argument(f"--{name}", required=True)
    args = ap.parse_args()
    dev = common.read_json(args.dev_questions)
    train = [{**q, "question_id": q.get("question_id", k)} for k, q in enumerate(common.load_jsonl(args.train_questions))]
    shared = {q["db_id"] for q in train} & {q["db_id"] for q in dev}
    if shared:
        raise SystemExit(f"these databases are in both parts of BIRD: {shared}")
    tok, texts, out = common.load_tokenizer("qwen25coder7"), {}, []
    sets = {"bird_train": (args.train, sorted({q["db_id"] for q in train}), train),
            **{name: (args.dev, dbs, dev) for name, dbs in DEV_SETS.items()}}
    for name, (root, dbs, questions) in sets.items():
        rng, count, missing = random.Random(4), Counter(), []
        for db in dbs:
            folder = Path(root) / db
            if not (folder / f"{db}.sqlite").exists():
                missing.append(db)
                continue
            text = describe(folder)
            if len(tok(text)["input_ids"]) > MAX_TOKENS[name]:
                count["databases with a long description"] += 1
                continue
            rows = take(name, folder, [q for q in questions if q["db_id"] == db], rng, count)
            if rows:
                texts[db] = text
                out += rows
        mine = [r for r in out if r["set"] == name]
        print(f"{name}: {len(mine)} questions on {len({r['db_id'] for r in mine})} databases; {dict(count)}; no file: {missing}", flush=True)
    common.write_jsonl(core.BIRD_QUESTIONS, out)
    common.write_json(core.BIRD_DESCRIPTIONS, texts)


if __name__ == "__main__":
    main()
