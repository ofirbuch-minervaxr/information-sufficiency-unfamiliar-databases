"""The parts of the three-answer system that need no GPU: questions, running SQL, merging answers, votes, the decision.

One question goes through five steps:
  1. write     a model writes several SQL queries for the question (candidates)
  2. run       every query runs on the database; the ones that fail are thrown out
  3. merge     queries that return the same rows become one answer
  4. vote      five judges each pick the best answer, alone, in shuffled order, not knowing who wrote what
  5. decide    the answer with the most votes comes first, up to two more follow; a split vote marks the question
"""
import functools
import json
import math
import os
import random
import re
import sys
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "utils"))
sys.path.insert(0, str(HERE.parent / "data"))
import common  # noqa: E402
import materialize_db  # noqa: E402
import spec_lib  # noqa: E402

RESULTS = common.ROOT / "Results" / "top3"
SECOND_NOTES = common.ROOT / "Data" / "top3" / "second_meaning_notes.json"
REAL_QUESTIONS = common.ROOT / "Data" / "real" / "student_club_questions.jsonl"
REAL_DB = "D:/suff_downloads/student_club/validation_database/student_club"   # or set SUFF_REAL_DB
BIRD_QUESTIONS = common.ROOT / "Data" / "real" / "bird_questions.jsonl"             # written by real_sets.py
BIRD_DESCRIPTIONS = common.ROOT / "Data" / "real" / "bird_descriptions.json"
BIRD_DEV = "D:/suff_downloads/bird_dev_databases/validation_database"        # or set SUFF_BIRD_DEV
NOTE_GIVES_THE_SECOND = {"fulfilment_warehouse:a04", "motor_insurance:a07"}   # everywhere else the note gives the first meaning
KINDS = {"full": "clear", "ambiguous": "two_meanings", "resolved": "settled", "amb_drop_r2": "one_left"}
LETTERS = "ABCDEFGHIJ"
MAX_CANDIDATES = 6   # what a judge can still read with care
PREVIEW_ROWS = 5


# ---------------------------------------------------------------- questions

def right_answers(row, spec):
    """One query for a question with one meaning, one per meaning for a question with two."""
    base = row["base_id"].split(":", 1)[1]
    for q in spec["questions"]:
        if q["id"] == base:
            return [{"meaning": "", "sql": q["sql"]}]
    a = next(a for a in spec["ambiguous"] if a["id"] == base)
    gold = [{"meaning": r["gloss"], "sql": r["sql"]} for r in a["readings"]]
    if row["label"] == "AMBIGUOUS":
        return gold
    if row["variant"] == "resolved" and row["base_id"] in NOTE_GIVES_THE_SECOND:
        return gold[1:]
    return gold[:1]   # a note or a missing column leaves the first meaning


def make_item(row, spec):
    return {"id": row["id"], "db_id": row["db_id"], "kind": KINDS.get(row["variant"], row["variant"]),
            "question": row["question"], "context": row["context"], "gold": right_answers(row, spec),
            "drop_columns": sorted(materialize_db.record_drops(row)[0])}


def move_note(context, old, new):
    """The same description with another note: `old` and `new` are {"table": .., "text": ..}."""
    lines = context.split("\n")
    k = next(i for i, ln in enumerate(lines) if ln.startswith(f"Table {old['table']}: ") and ln.endswith(old["text"]))
    lines[k] = lines[k][:-len(old["text"])].rstrip() + ("" if lines[k][:-len(old["text"])].rstrip() != f"Table {old['table']}:" else " ")
    k = next(i for i, ln in enumerate(lines) if ln.startswith(f"Table {new['table']}: "))
    lines[k] = f"{lines[k].rstrip()} {new['text']}"
    return "\n".join(lines)


def second_meaning(split):
    """The settled questions of a split once more, with a note that settles the OTHER meaning. In the data the note points to
    the first meaning on the list (but for two questions), so a model could be right by habit; here a habit is wrong."""
    notes, out = common.read_json(SECOND_NOTES), []
    for row in common.load_jsonl(common.DATA, split):
        if row["variant"] == "resolved":
            spec = spec_lib.load_spec(common.spec_path(row["db_id"]))
            a = next(a for a in spec["ambiguous"] if a["id"] == row["base_id"].split(":", 1)[1])
            note, second = notes[row["db_id"]][a["id"]], a["readings"][0 if row["base_id"] in NOTE_GIVES_THE_SECOND else 1]
            out.append({"id": f"{row['base_id']}:resolved_second", "db_id": row["db_id"], "kind": "settled", "question": row["question"],
                        "context": move_note(row["context"], a["resolving_note"], note),
                        "gold": [{"meaning": second["gloss"], "sql": second["sql"]}], "drop_columns": []})
    return out


def load_items(split, kinds=("clear", "two_meanings", "settled")):
    """The questions of a split. "train120" is a fixed sample from the training databases (more questions to develop on),
    "student_club" the real questions of real_questions.py, "audit" the questions that a person has already labelled,
    "val_second" and "test_second" the settled questions with a note for the other meaning, "real_val" and "real_test"
    the real questions of real_sets.py ("bird_train" are those to learn from)."""
    if split.endswith("_second"):
        return second_meaning(split.removesuffix("_second"))
    if split == "student_club":     # real questions of BIRD; the database file stays where it was downloaded
        folder = Path(os.environ.get("SUFF_REAL_DB", REAL_DB))
        return [{**r, "db_file": str(folder / "student_club.sqlite")} for r in common.load_jsonl(REAL_QUESTIONS)]
    if split in ("bird_train", "real_val", "real_test"):     # more real questions, for round 4; only the last two are ever run
        texts, folder = common.read_json(BIRD_DESCRIPTIONS), Path(os.environ.get("SUFF_BIRD_DEV", BIRD_DEV))
        return [{"id": r["id"], "db_id": r["db_id"], "kind": "clear", "question": r["question"], "drop_columns": [],
                 "context": texts[r["db_id"]] + (f"\nBusiness terms:\n  - {r['hint']}" if r["hint"] else ""),
                 "gold": [{"meaning": "", "sql": r["sql"]}], "db_file": str(folder / r["db_id"] / f"{r['db_id']}.sqlite")}
                for r in common.load_jsonl(BIRD_QUESTIONS) if r["set"] == split]
    if split == "audit":            # of the 60 questions that a person has already labelled: the answerable ones outside the test set
        ids = set(common.read_json(common.ROOT / "Data" / "audit" / "audit60_map.json").values())
        rows = [r for r in common.load_jsonl(common.DATA, "test")
                if r["id"] in ids and r["label"] != "NOT_ANSWERABLE" and KINDS.get(r["variant"]) not in kinds]
        return [make_item(r, spec_lib.load_spec(common.spec_path(r["db_id"]))) for r in rows]
    if split == "train120":
        items, rng = load_items("train"), random.Random(120)
        return [i for k in KINDS.values() if k in kinds
                for i in rng.sample([i for i in items if i["kind"] == k], 40)]
    specs, out = {}, []
    for row in common.load_jsonl(common.DATA, split):
        if KINDS.get(row["variant"]) in kinds:
            spec = specs.setdefault(row["db_id"], spec_lib.load_spec(common.spec_path(row["db_id"])))
            out.append(make_item(row, spec))
    return out


class Databases:
    """Opens each database once. Queries written by a model may only read."""

    def __init__(self):
        self.open = {}

    def get(self, item):
        key = (item["db_id"], tuple(item.get("drop_columns", ())), item.get("db_file"))
        if key not in self.open:
            if item.get("db_file"):
                self.open[key] = materialize_db.open_readonly(item["db_file"])
            else:
                spec = spec_lib.load_spec(common.spec_path(item["db_id"]))
                self.open[key] = spec_lib.connect(spec, item.get("drop_columns", ()))
        return self.open[key]

    def run(self, item, sql):
        return spec_lib.run_select(self.get(item), sql)


# ---------------------------------------------------------------- the description of a database

def notes(context):
    """The sentence of every table and the business terms: the places where a description settles what a word means.
    They are repeated beside the question, because small models overlook them inside a long description."""
    head, _, terms = context.partition("Business terms:")
    found = [f"{m.group(1)}: {m.group(2).strip()}" for m in re.finditer(r"^Table (\w+): (.+)$", head, re.M)]
    return found + [ln.strip(" -") for ln in terms.splitlines() if ln.strip(" -")]


def without_rows(context):
    """The description without its sample rows, for a model that should not quote values."""
    return re.sub(r"^Sample rows.*?(?=^\S|\Z)", "", context, flags=re.M | re.S).strip()


# ---------------------------------------------------------------- reading what a model wrote

FENCE = re.compile(r"```(?:sql|sqlite)?\s*(.*?)```", re.S | re.I)
START = re.compile(r"\b(SELECT\b|WITH\s+(?:RECURSIVE\s+)?\w+\s*(?:\([^)]*\)\s*)?AS\s*\()", re.I)


def clean_sql(text):
    """The first statement of a piece of text, or None when it holds no query."""
    m = START.search(text or "")
    if not m:
        return None
    sql = text[m.start():]
    sql = re.split(r";|```|\n\s*\n(?=[A-Z#*])(?!(?:SELECT|WITH|FROM|WHERE|GROUP|HAVING|ORDER|LIMIT|UNION|JOIN|LEFT|INNER)\b)", sql)[0].strip()
    return sql or None


def read_one(reply):
    blocks = FENCE.findall(reply)
    return clean_sql(blocks[0] if blocks else reply)


def read_many(reply):
    """[(meaning, sql)] from a reply that lists meanings, each followed by a ```sql block."""
    out, last = [], 0
    for m in FENCE.finditer(reply):
        sql = clean_sql(m.group(1))
        before = [ln.strip(" *#-\t") for ln in reply[last:m.start()].splitlines() if ln.strip(" *#-\t")]
        last = m.end()
        if sql:
            text = next((ln for ln in reversed(before) if len(ln) > 8), "")
            text = re.sub(r"^(?:Meaning\s*)?\d*\s*[.:)]?\s*", "", text, flags=re.I).strip(" *:")
            out.append((text, sql))
    return out


# ---------------------------------------------------------------- answers

def tidy(rows, decimals=2):
    """Numbers with two decimals, rounded as SQLite's own ROUND does it: 0.625 becomes 0.63 (Python would say 0.62)."""
    k = 10 ** decimals

    def cut(v):
        return math.copysign(math.floor(abs(v) * k + 0.5 + 1e-7) / k, v) if isinstance(v, float) and math.isfinite(v) else v
    return [tuple(cut(v) for v in row) for row in rows]


def once(rows):
    """Every row one time."""
    seen = {}
    for row in rows:
        seen.setdefault(tuple(repr(spec_lib._value(v)) for v in row), row)
    return list(seen.values())


def is_right(rows, gold_rows):
    """The rows that the right query returns. Extra columns are allowed, and a row that is listed twice is no mistake (the
    check that belongs to the BIRD questions does not count repeated rows either). Two decimals count; an answer that is
    rounded to one decimal is right too."""
    if rows is None or gold_rows is None:
        return False
    a, b = tidy(rows), tidy(gold_rows)
    pairs = [(a, b), (once(a), once(b))]
    if (a == tidy(rows, 1)) != (b == tidy(gold_rows, 1)):      # one of the two was rounded to one decimal: 8.3 is right for 8.33
        pairs += [(tidy(rows, 1), tidy(gold_rows, 1)), (tidy(once(rows), 1), tidy(once(gold_rows), 1))]
    return any(spec_lib.same_result(x, y) or spec_lib.contains_result(x, y) for x, y in pairs)


def same_answer(a, b):
    """The same rows; one of the two may show extra columns."""
    return is_right(a, b) or is_right(b, a)


def merge(item, drafts, dbs):
    """Run the drafts [{source, sql, meaning}] and join those that give the same answer.

    Returns (answers, failed). An answer keeps its first query, so the config names the most reliable writer first, and all
    its sources."""
    answers, failed = [], []
    for d in drafts:
        rows, error = dbs.run(item, d["sql"]) if d["sql"] else (None, "no SQL in the reply")
        if error:
            failed.append({**d, "error": error[:200]})
            continue
        for a in answers:
            if same_answer(a["rows"], rows):
                a["sources"].append(d["source"])
                if not a["meaning"] and d.get("meaning"):
                    a["meaning"] = d["meaning"]
                break
        else:
            answers.append({"sql": d["sql"], "rows": rows, "sources": [d["source"]], "meaning": d.get("meaning", "")})
    return answers, failed


def preview(rows, limit=PREVIEW_ROWS):
    """A result as short text."""
    if not rows:
        return "no rows"
    shown = "; ".join(", ".join("NULL" if v is None else str(round(v, 2) if isinstance(v, float) else v) for v in r)
                      for r in rows[:limit])
    return shown if len(rows) <= limit else f"{shown}; ... ({len(rows)} rows)"


def plain(result):
    """The short result in words a business user knows."""
    return {"NULL": "no value", "no rows": "nothing found"}.get(result, result)


def short(text):
    """A description without its opening words ("The query returns the name of..." -> "The name of...")."""
    out = re.sub(r"^(?:The|This) (?:SQL )?query (?:returns|lists|retrieves|shows|finds|gives|calculates|computes|identifies|selects)\s+", "",
                 text.strip())
    out = re.sub(r"^(?:The|This) (?:SQL )?query counts\s+", "The count of ", out).replace("The count of the number of", "The number of")
    return out[:1].upper() + out[1:]


# ---------------------------------------------------------------- votes

def shuffled(n, item_id, judge):
    """The order in which one judge sees the answers of one question."""
    order = list(range(n))
    random.Random(f"{item_id}|{judge}").shuffle(order)
    return order


def ballot(answers, order):
    """The answers as one judge sees them. Nothing says who wrote an answer or how often it came up."""
    parts = []
    for letter, i in zip(LETTERS, order):
        a = answers[i]
        parts.append(f"Answer {letter}\nWhat it returns: {a['describe']}\nSQL: {' '.join(a['sql'].split())}\n"
                     f"Result: {a.get('preview') or preview(a['rows'])}")
    return "\n\n".join(parts)


def queries(answers):
    """The queries of all answers, for the model that says how they differ."""
    return "\n\n".join(f"Query {letter}:\n{' '.join(a['sql'].split())}" for letter, a in zip(LETTERS, answers))


def read_differences(reply, n):
    """One short text per answer. An answer without a line, or with the same words as another one, gets an empty text."""
    lines = dict(re.findall(r"^\W*(?:Query\s+)?([A-J])\W*[:.)]\s*(\S.*?)\s*$", reply, re.M))
    found = [lines.get(letter, "").strip(" .*`\"'") for letter in LETTERS[:n]]
    return [t if [x.casefold() for x in found].count(t.casefold()) == 1 else "" for t in found]


BEST = re.compile(r"BEST\W*\s*(?:Answer\s*)?\(?(NONE|[A-J])\b", re.I)
ALSO = re.compile(r"ALSO\W*\s*([^\n]*)", re.I)


def says_none(reply):
    """The judge finds no answer right. That is a clear vote, though not for an answer."""
    found = BEST.findall(reply)
    return bool(found) and found[-1].upper() == "NONE"


def read_vote(reply, order):
    """(index of the best answer, sorted indices of the others that are also reasonable), or (None, [])."""
    found = BEST.findall(reply)
    if not found or says_none(reply):
        return None, []
    n = len(order)
    best = LETTERS.index(found[-1].upper())
    if best >= n:
        return None, []
    also = ALSO.findall(reply)
    text = also[-1] if also else ""
    letters = set() if re.search(r"\bnone\b", text, re.I) else set(re.findall(r"\b([A-J])\b", text))
    picked = {LETTERS.index(x) for x in letters if LETTERS.index(x) < n} - {best}
    return order[best], sorted(order[i] for i in picked)


# ---------------------------------------------------------------- the decision

def tally(answers, votes):
    """Votes and 'also reasonable' marks per answer."""
    best = Counter(v["best"] for v in votes if v["best"] is not None)
    fits = Counter(i for v in votes if v["best"] is not None for i in {v["best"], *v["also"]})
    return [{"votes": best[i], "fits": fits[i], "drafts": len(a["sources"])} for i, a in enumerate(answers)]


def rank(counts, stays=None, unless=4):
    """Most votes first; then the most 'reasonable' marks; then how many drafts led to it; then the first written.
    `stays`: the answer that comes first all the same, unless at least `unless` judges choose the same other one."""
    order = sorted(range(len(counts)), key=lambda i: (-counts[i]["votes"], -counts[i]["fits"], -counts[i]["drafts"], i))
    if stays is None or order[0] == stays or counts[order[0]]["votes"] >= unless:
        return order
    return [stays] + [i for i in order if i != stays]


def who_stays(answers, first):
    """The answer that the config puts first ("first": {"draft": "w7.trained_writer_notes:1", "unless_votes": 4}), if any."""
    return next((k for k, a in enumerate(answers) if first and first["draft"] in a["sources"]), None)


def split_vote(counts, others=2):
    """The first rule: 5-0 and 4-1 are clear, 3-2 or wider is a sign of two meanings. So at least two judges chose another
    answer than the first one. A vote that cannot be read says nothing."""
    votes = [c["votes"] for c in counts]
    return bool(votes) and sum(votes) - max(votes) >= others


def second_fits(counts, share, judges):
    """The second rule: at least `share` of the judges find a second answer reasonable too."""
    fits = sorted((c["fits"] for c in counts), reverse=True)
    return len(fits) > 1 and fits[1] >= share * judges


def marked(counts, rule, judges, doubt=None):
    """Does the question get the mark "can mean more than one thing"? Any sign named in the config is enough:
    "judges_who_chose_another": 2               at least 2 judges chose another answer than the first one (3-2 or wider)
    "judges_who_accept_a_second_answer": 3      at least 3 judges find another answer reasonable too
    "interim_judge_at_least": 0.4               our interim model gives "two meanings" at least this probability
    "trained_writer_at_least": 0.5              the same for the writer we trained
    "average_of_both_at_least": 0.5             the same for the average of the two
    `doubt`: {"interim": probability, "writer": probability}, as far as they are known."""
    doubt = doubt or {}
    signs = {"judges_who_chose_another": lambda x: split_vote(counts, x),
             "judges_who_accept_a_second_answer": lambda x: second_fits(counts, x / judges, judges),
             "interim_judge_at_least": lambda x: doubt.get("interim", 0.0) >= x,
             "trained_writer_at_least": lambda x: doubt.get("writer", 0.0) >= x,
             "average_of_both_at_least": lambda x: bool(doubt) and sum(doubt.values()) / len(doubt) >= x}
    return any(signs[name](x) for name, x in rule.items())


# ---------------------------------------------------------------- agreement

def cohen(a, b):
    n = len(a)
    if not n:
        return float("nan")
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in ca) / (n * n)
    return float("nan") if pe == 1 else (po - pe) / (1 - pe)


def fleiss(table):
    """Fleiss' kappa. `table`: one list of labels per question, the same number of raters in each."""
    if not table:
        return float("nan")
    n, k = len(table), len(table[0])
    labels = sorted({x for row in table for x in row}, key=str)
    counts = [[row.count(x) for x in labels] for row in table]
    per_item = [(sum(c * c for c in row) - k) / (k * (k - 1)) for row in counts]
    share = [sum(row[j] for row in counts) / (n * k) for j in range(len(labels))]
    pe = sum(p * p for p in share)
    po = sum(per_item) / n
    return float("nan") if pe == 1 else (po - pe) / (1 - pe)


def krippendorff(table):
    """Krippendorff's alpha for named answers. Like Fleiss' kappa, but a missing rating (None) is allowed."""
    rows = [[x for x in row if x is not None] for row in table]
    rows = [row for row in rows if len(row) > 1]
    if not rows:
        return float("nan")
    total = Counter(x for row in rows for x in row)
    n = sum(total.values())
    seen = sum(sum(c * (len(row) - c) for c in Counter(row).values()) / (len(row) - 1) for row in rows) / n
    by_chance = sum(c * (n - c) for c in total.values()) / (n * (n - 1))
    return float("nan") if by_chance == 0 else 1 - seen / by_chance


def pairwise(table):
    """The share of judge pairs that agree, averaged over the questions."""
    k = len(table[0]) if table else 0
    return sum(sum(c * (c - 1) for c in Counter(row).values()) / (k * (k - 1)) for row in table) / len(table) if table else float("nan")


def blind_choice_kappa(table, options):
    """The agreement beyond a blind choice (Randolph's free-marginal kappa): chance is 1 / `options`, the number of answers of
    each question. Fleiss' kappa expects categories that mean the same in every question; "the second answer" does not."""
    if not table:
        return float("nan")
    by_chance = sum(1 / n for n in options) / len(options)
    return (pairwise(table) - by_chance) / (1 - by_chance)


@functools.lru_cache(maxsize=None)      # read once: an edit while a long run goes on changes nothing in it
def load_prompt(name):
    return (HERE / "prompts" / f"{name}.md").read_text(encoding="utf-8").strip()


def dump(obj):
    return json.dumps(obj, ensure_ascii=False)


# ---------------------------------------------------------------- the strict check: larger, reshuffled copies of a database

DAY = re.compile(r"\d{4}-\d{2}-\d{2}")


def _other_value(v, values, rng):
    """A new value in the style of a column: another code or category, or a nearby number or date."""
    v = rng.choice(values)
    if isinstance(v, bool) or v is None:
        return v
    if isinstance(v, (int, float)):
        few = len(set(values)) <= 6 and all(x is None or (float(x).is_integer() and abs(x) < 10) for x in values)
        if few:
            return v
        moved = v * rng.uniform(0.6, 1.4)
        return round(moved) if isinstance(v, int) else round(moved, 2)
    if DAY.match(v) and rng.random() < 0.7:
        days = timedelta(days=rng.randint(-45, 45))
        try:
            return (date.fromisoformat(v[:10]) + days).isoformat() + v[10:]
        except OverflowError:      # 9999-12-31 stands for "no end date" and has to stay what it is
            return v
    return v


def reshuffled(spec, seed, times=4):
    """The same tables, `times` as long, with new values in every row: a wrong query rarely gives the right rows by luck.

    Ids stay unique, a column that points to another table gets random ids of that table, and names stay different."""
    rng = random.Random(f"{spec['db_id']}:copy{seed}")
    parents = {a: b for a, b in spec.get("foreign_keys", [])}
    columns, tables = {}, []
    for t in spec["tables"]:      # ids first: the pointers need them
        for i, c in enumerate(t["columns"]):
            if c.get("pk"):
                old = [row[i] for row in t["rows"]]
                more = len(old) * (times - 1)
                columns[f"{t['name']}.{c['name']}"] = old + (
                    [max(old) + k + 1 for k in range(more)] if all(isinstance(v, int) for v in old)
                    else [f"{old[k % len(old)]}-{k}" for k in range(more)])
    for t in spec["tables"]:
        n = len(t["rows"]) * times
        for i, c in enumerate(t["columns"]):
            name, values = f"{t['name']}.{c['name']}", [row[i] for row in t["rows"]]
            if name in parents and parents[name] in columns:
                pool = columns[parents[name]]     # mostly the ids of the real rows, which are the ones questions name
                real = pool[:len(pool) // times]
                new = [None if None in values and rng.random() < 0.1
                       else rng.choice(real if rng.random() < 0.8 else pool) for _ in range(n)]
                if not c.get("pk"):
                    columns[name] = new
            elif name not in columns:
                text = [v for v in values if isinstance(v, str) and not DAY.match(v)]
                if len(text) == len(values) == len(set(values)):   # names: each stays unique, and no new one holds an old one
                    names = [f"{values[k % len(values)][::-1]} {k // len(values) + 2}" for k in range(n - len(values))]
                    columns[name] = rng.sample(values, len(values)) + rng.sample(names, len(names))
                else:
                    columns[name] = [_other_value(None, values, rng) for _ in range(n)]
        tables.append({**t, "rows": [list(r) for r in
                                     zip(*(columns[f"{t['name']}.{c['name']}"] for c in t["columns"]))]})
    return {**spec, "tables": tables}


LAST_ORDER = re.compile(r"\bORDER\s+BY\b(?:(?!\bORDER\s+BY\b).)*?(\s+LIMIT\s+\d+\s*)$", re.I | re.S)


def has_tie(con, back, sql, rows):
    """Does the answer depend on the order of equal rows? `back` holds the same tables, stored in reverse order."""
    return not spec_lib.same_result(rows, spec_lib.run_select(back, sql)[0]) or tie_at_the_limit(con, sql, rows)


def tie_at_the_limit(con, sql, rows):
    """Does the last LIMIT cut between equal rows? Then chance decides which of them the query shows."""
    last = LAST_ORDER.search(sql)
    if not last or last.group().count("(") != last.group().count(")"):
        return False
    by_chance = f"{sql[:last.start(1)]}, RANDOM(){last.group(1)}"
    return any(not spec_lib.same_result(rows, spec_lib.run_select(con, by_chance)[0]) for _ in range(16))


def says_little(rows):
    """No rows, zero or NULL: many wrong queries give that too."""
    return not rows or all(v is None or v == 0 for row in rows for v in row)


class Copies:
    """Do two queries give the same rows on reshuffled copies of the question's database?

    Ten copies are used. A copy is passed over, and the next one taken, when the right query has a tie there, or when its
    answer there says little."""

    def __init__(self, copies=10, tries=60):
        self.copies, self.tries, self.open, self.gold = copies, tries, {}, {}

    def get(self, item, k):
        drop = tuple(item.get("drop_columns", ()))
        if (item["db_id"], drop, k) not in self.open:
            copy = reshuffled(spec_lib.load_spec(common.spec_path(item["db_id"])), k)
            back = {**copy, "tables": [{**t, "rows": t["rows"][::-1]} for t in copy["tables"]]}
            self.open[item["db_id"], drop, k] = [spec_lib.connect(c, drop) for c in (copy, back)]
        return self.open[item["db_id"], drop, k]

    def usable(self, item, gold_sql):
        key = (item["db_id"], tuple(item.get("drop_columns", ())), gold_sql)
        if key not in self.gold:
            good, weak = [], []
            for k in range(self.tries):
                if len(good) == self.copies:
                    break
                con, back = self.get(item, k)
                rows = spec_lib.run_select(con, gold_sql)[0]
                if not has_tie(con, back, gold_sql, rows):
                    (weak if says_little(rows) else good).append((con, rows))
            self.gold[key] = good if 2 * len(good) >= self.copies else (good + weak)[:self.copies]
        return self.gold[key]

    def share(self, item, sql, gold_sql, column=None):
        """On which share of the copies does `sql` give the right rows (with `column`: that one column of them)?"""
        found = self.usable(item, gold_sql)
        same = sum(is_right(spec_lib.run_select(con, sql)[0], rows if column is None else [(r[column],) for r in rows]) for con, rows in found)
        return same / len(found) if found else 1.0

    def agree(self, item, sql, gold_sql):
        return self.share(item, sql, gold_sql) == 1.0
