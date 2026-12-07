"""The real-database test set: BIRD dev `student_club` with its human-written questions (build plan section 6.5).

Usage (from the repository root; downloads are listed in the build plan, section 12):
  python -I -X utf8 Code/data/real_db_to_spec.py select --db <student_club folder> --questions <BIRD dev json>
      writes Data/real/bird_selection.json: 25 questions whose gold SQL runs, to be annotated
  python -I -X utf8 Code/data/real_db_to_spec.py build --db <student_club folder>
      reads Data/real/bird_selection.json, Data/real/bird_annotations.json and, if present,
      Data/real/human_questions.json; writes Data/real/student_club.json (spec) and Data/real/real_v1.jsonl

Column docs come from the BIRD description files. The zip_code table (41,877 rows) is cut to its first 3 rows and the
codes the members use; a question is only taken when its gold result is the same on the cut database.
"""
import argparse
import csv
import random
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "utils"))
import build_dataset  # noqa: E402
import common  # noqa: E402
import materialize_db  # noqa: E402
import spec_lib  # noqa: E402

REAL = common.ROOT / "Data" / "real"
TABLES = ["member", "major", "zip_code", "event", "attendance", "budget", "expense", "income"]
LABELS = {"member.first_name", "member.last_name", "event.event_name", "major.major_name",
          "expense.expense_description"}
N_BIRD = 25


def description_files(folder):
    """"table.column" (lower case) -> one-line doc built from the BIRD description CSVs."""
    docs = {}
    for path in sorted(Path(folder, "database_description").glob("*.csv")):
        raw = path.read_bytes()
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw.decode("cp1252")
        for row in csv.DictReader(text.splitlines(keepends=True)):
            column = (row.get("original_column_name") or "").strip()
            if not column:
                continue
            parts = []
            for key in ("column_description", "value_description"):
                raw_value = (row.get(key) or "").replace("•", ";").replace(chr(0xFFFD), ";")  # bullets, some broken
                value = " ".join(raw_value.split())
                value = value.replace("commonsense evidence:", "").strip(" .;")
                if value and value.lower() != column.lower().replace("_", " ") and value not in parts:
                    parts.append(value)
            docs[f"{path.stem.lower()}.{column.lower()}"] = ". ".join(parts) + "." if parts else ""
    return docs


def read_database(folder):
    """The spec's tables and foreign keys from the SQLite file (zip_code cut as described above)."""
    con = sqlite3.connect(f"file:{Path(folder, 'student_club.sqlite').as_posix()}?mode=ro", uri=True)
    docs = description_files(folder)
    used_zips = {z for (z,) in con.execute("SELECT zip FROM member")}
    tables, foreign_keys = [], []
    for name in TABLES:
        info = con.execute(f'PRAGMA table_info("{name}")').fetchall()
        single_pk = sum(1 for c in info if c[5]) == 1
        columns = []
        for c in info:
            column = {"name": c[1], "type": c[2].upper(), "doc": docs.get(f"{name}.{c[1].lower()}", "")}
            if c[5] and single_pk:
                column["pk"] = True
            if f"{name}.{c[1]}" in LABELS:
                column["label"] = True
            columns.append(column)
        rows = [list(r) for r in con.execute(f'SELECT * FROM "{name}"')]
        if name == "zip_code":
            rows = rows[:3] + [r for r in rows[3:] if r[0] in used_zips]
        tables.append({"name": name, "description": "", "columns": columns, "rows": rows})
        for f in con.execute(f'PRAGMA foreign_key_list("{name}")').fetchall():
            foreign_keys.append([f"{name}.{f[3]}", f"{f[2].lower()}.{f[4]}"])
    return {"db_id": "student_club", "domain": "a university student club",
            "meta": {"domain_group": "real", "author_model": "bird", "spec_version": 1}, "tables": tables,
            "foreign_keys": sorted(foreign_keys)}, con


def eligible(spec, original, question):
    """(analysis, None) when the gold SQL runs and gives the same non-trivial result on the spec's database."""
    con = spec_lib.connect(spec)
    info = spec_lib.analyse(spec, con, question["SQL"])
    if info["error"]:
        return None, f"does not run: {info['error']}"
    try:
        wanted = original.execute(question["SQL"]).fetchall()
    except sqlite3.Error as error:
        return None, f"does not run on the original: {error}"
    if not spec_lib.same_result(info["rows"], wanted):
        return None, "different result on the cut database"
    rows = info["rows"]
    if not rows or (len(rows) == 1 and all(v in (None, 0) for v in rows[0])) or len(rows) > 40:
        return None, "empty, zero or very long result"
    return info, None


def select(args):
    spec, original = read_database(args.db)
    questions = [q for q in common.read_json(args.questions) if q["db_id"] == "student_club"]
    keys = spec_lib.key_columns(spec)
    good, why = [], {}
    for q in questions:
        info, reason = eligible(spec, original, q)
        if reason:
            why[reason.split(":")[0]] = why.get(reason.split(":")[0], 0) + 1
            continue
        good.append(dict(q, needs_columns=sorted(info["reads"] - keys)))
    good = [q for q in good if q["needs_columns"]]
    chosen = random.Random(25).sample(good, N_BIRD)
    common.write_json(REAL / "bird_selection.json", {
        "source": "birdsql/bird_sql_dev_20251106 (CC BY-SA 4.0)", "student_club_questions": len(questions),
        "eligible": len(good), "not_eligible": why,
        "questions": [{"id": f"b{n:02d}", "question_id": q["question_id"], "text": q["question"], "sql": q["SQL"],
                       "evidence": q["evidence"], "difficulty": q["difficulty"], "needs_columns": q["needs_columns"]}
                      for n, q in enumerate(sorted(chosen, key=lambda q: q["question_id"]), start=1)]})
    print(f"{len(questions)} questions, {len(good)} eligible ({why}); {N_BIRD} chosen -> Data/real/bird_selection.json")


def assemble(spec, selection, annotations, human):
    """Add questions and glossary lines to the spec read from the database."""
    questions, ambiguous, evidence = [], [], []
    for q in selection["questions"]:
        note = annotations[q["id"]]
        questions.append({"id": q["id"], "text": q["text"], "sql": q["sql"], "needs_columns": q["needs_columns"],
                          "concepts": note["concepts"], "needs_docs": note.get("needs_docs", [])})
        evidence.append(q["evidence"])
    for q in (human or {}).get("questions", []):
        questions.append(q)
        evidence.append(q.get("evidence", ""))
    ambiguous = (human or {}).get("ambiguous", [])
    lines = []
    for text in evidence:
        for part in (p.strip(" .") for p in str(text).split(";")):
            if part and not part.startswith("[") and part.lower() not in {x.lower() for x in lines}:  # "[Remove Evidence]"
                lines.append(part)
    spec["glossary"] = [{"term": "", "definition": d} for d in lines]
    spec.setdefault("meta", {})["terms_name_columns"] = True  # BIRD evidence quotes column names (see render_context)
    spec["questions"], spec["ambiguous"] = questions, ambiguous
    return spec


def check_annotations(spec):
    cols = spec_lib.columns(spec)
    problems = []
    for q in spec["questions"] + spec["ambiguous"]:
        for c in q["needs_columns"]:
            if c not in cols:
                problems.append(f"{q['id']}: unknown column {c}")
            elif not q.get("concepts", {}).get(c):
                problems.append(f"{q['id']}: no concept phrase for {c}")
        for d in q.get("needs_docs", []):
            if d["column"] not in q["needs_columns"] or not cols[d["column"]].get("doc"):
                problems.append(f"{q['id']}: needs_docs {d['column']} is not a needed, documented column")
    if problems:
        raise SystemExit("\n".join(problems))


def build(args):
    spec, _ = read_database(args.db)
    human_path = REAL / "human_questions.json"
    human = common.read_json(human_path) if human_path.exists() else None
    spec = assemble(spec, common.read_json(REAL / "bird_selection.json"),
                    common.read_json(REAL / "bird_annotations.json")["questions"], human)
    check_annotations(spec)
    common.write_json(REAL / "student_club.json", spec)
    builder = build_dataset.DatabaseBuilder(spec, "real", build_dataset.V10, seed=7)
    rows = builder.build()
    if args.drops and Path(args.drops).exists():
        drops = common.read_json(args.drops)
        if drops.get("checked_sha256") not in (None, common.sha256_text(common.jsonl_text(rows))):
            raise SystemExit("the real set changed since its necessity check: run it again")
        rows = build_dataset.apply_drops(rows, drops["drop_ids"])
    common.write_jsonl(common.REAL, rows)
    materialize_db.materialize([REAL / "student_club.json"], rows)
    print(f"{len(rows)} real items -> {common.rel(common.REAL)}; skipped: {dict(builder.skipped)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["select", "build"])
    ap.add_argument("--db", required=True, help="the downloaded student_club folder")
    ap.add_argument("--questions", help="the downloaded BIRD dev JSON")
    ap.add_argument("--drops", default=str(REAL / "necessity_drops.json"))
    args = ap.parse_args()
    {"select": select, "build": build}[args.command](args)


if __name__ == "__main__":
    main()
