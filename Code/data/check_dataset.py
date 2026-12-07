"""Checks that make the labels trustworthy (build plan section 6.3 and Step 4). Exit code 1 on any failure.

Usage:  python Code/data/check_dataset.py [--data Data/processed/suff_v1.jsonl] [--specs Data/raw/specs]
        [--no-tokenizer]

- execution checks on every item: the gold SQL on the database that item sees
- no database and no domain group in two splits
- every removal context (drop_col, drop_doc, drop_table, drop_term) has exactly one ANSWERABLE twin
- no duplicate (question, context); a needed doc is never blank by accident
- no question outside needs_terms contains a glossary term
- the longest prompt plus answer fits in 2,048 Qwen tokens (4,096 for the real set, which is only evaluated)
"""
import argparse
import collections
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "utils"))
import common  # noqa: E402
import materialize_db  # noqa: E402
import spec_lib  # noqa: E402

EXPECTED = {
    "full": "ANSWERABLE", "drop_col": "NOT_PRESENT", "pair_drop_col": "ANSWERABLE", "drop_doc": "UNDERSPECIFIED",
    "pair_drop_doc": "ANSWERABLE", "blank_plain_doc": "ANSWERABLE", "drop_table": "NOT_PRESENT",
    "pair_drop_table": "ANSWERABLE", "drop_term": "UNDERSPECIFIED", "pair_drop_term": "ANSWERABLE",
    "ambiguous": "AMBIGUOUS", "resolved": "ANSWERABLE", "resolved_other": "AMBIGUOUS", "amb_drop_r2": "ANSWERABLE",
    "amb_drop_both": "NOT_PRESENT"}
PAIRED = ["drop_col", "drop_doc", "drop_table", "drop_term"]
MAX_TOKENS = 2048
REAL_MAX_TOKENS = 4096  # real database text is longer; evaluation has no hard limit


class Checker:
    def __init__(self, specs):
        self.specs = specs
        self.items = {db: {x["id"]: x for x in s["questions"] + s.get("ambiguous", [])} for db, s in specs.items()}
        self.dbs = {}
        self.gold = {}
        self.failures = []

    def fail(self, record_id, message):
        self.failures.append(f"{record_id}: {message}")

    def database(self, record):
        drop_columns, drop_tables = materialize_db.record_drops(record)
        key = (record["db_id"], drop_columns, drop_tables)
        if key not in self.dbs:
            self.dbs[key] = spec_lib.connect(self.specs[record["db_id"]], drop_columns, drop_tables)
        return self.dbs[key]

    def full_result(self, db_id, sql):
        key = (db_id, sql)
        if key not in self.gold:
            con = self.database({"db_id": db_id, "removed": None})
            self.gold[key] = spec_lib.run_sql(con, sql)
        return self.gold[key]

    def execution(self, r, item):
        con, v, db = self.database(r), r["variant"], r["db_id"]

        def runs_as_full(sql):
            rows, error = spec_lib.run_sql(con, sql)
            return error is None and spec_lib.same_result(rows, self.full_result(db, sql)[0])

        def fails(sql):
            return spec_lib.run_sql(con, sql)[1] is not None

        if "readings" in item:
            first, second = (x["sql"] for x in item["readings"])
            if v in ("ambiguous", "resolved", "resolved_other"):
                a, b = self.full_result(db, first)[0], self.full_result(db, second)[0]
                if not (runs_as_full(first) and runs_as_full(second)):
                    self.fail(r["id"], "a reading does not run")
                elif spec_lib.same_result(a, b):
                    self.fail(r["id"], "the two readings give the same result")
            elif v == "amb_drop_r2" and not (runs_as_full(first) and fails(second)):
                self.fail(r["id"], "reading 1 must run unchanged and reading 2 must fail")
            elif v == "amb_drop_both" and not (fails(first) and fails(second)):
                self.fail(r["id"], "both readings must fail")
        elif v in ("drop_col", "drop_table"):
            if not fails(item["sql"]):
                self.fail(r["id"], "the gold SQL still runs after the removal")
        elif not runs_as_full(item["sql"]):
            self.fail(r["id"], "the gold SQL of an answerable context does not give the full result")

    def docs_present(self, r, item):
        """Every doc the question needs is shown, unless it is the one removed on purpose."""
        spec = self.specs[r["db_id"]]
        cols = spec_lib.columns(spec)
        removed = r.get("removed") or {}
        shown, table = set(), None
        for line in r["context"].splitlines():
            if line.startswith("Table "):
                table = line[6:].split(":", 1)[0]
            elif line.startswith("  - ") and table:
                name = line[4:].split(" ", 1)[0]
                if ": " in line:
                    shown.add(f"{table}.{name}")
        for d in item.get("needs_docs", []):
            c = d["column"]
            if removed.get("target") in (c, spec_lib.table_of(c)):
                continue
            if c in cols and c not in shown:
                self.fail(r["id"], f"the needed doc of {c} is blank")

    def check(self, rows):
        split_of_db, split_of_group = collections.defaultdict(set), collections.defaultdict(set)
        seen = collections.Counter()
        contexts = collections.defaultdict(list)
        for r in rows:
            item = self.items[r["db_id"]].get(r["base_id"].split(":", 1)[1])
            if item is None or item["text"] != r["question"]:
                self.fail(r["id"], "does not match a question of its spec")
                continue
            split_of_db[r["db_id"]].add(r["split"])
            split_of_group[r["domain_group"]].add(r["split"])
            fine = r["reason"] or r["label"]
            if EXPECTED.get(r["variant"]) != fine:
                self.fail(r["id"], f"variant {r['variant']} must be {EXPECTED.get(r['variant'])}, not {fine}")
            if r["db_variant"] != spec_lib.db_variant(*materialize_db.record_drops(r)):
                self.fail(r["id"], "db_variant does not match what was removed")
            self.execution(r, item)
            self.docs_present(r, item)
            for g in self.specs[r["db_id"]].get("glossary", []):
                term = g.get("term")
                if term and term not in item.get("needs_terms", []) and spec_lib.mentions(r["question"], term):
                    self.fail(r["id"], f"the question uses the glossary term '{term}' without needing it")
            seen[(r["question"], r["context"])] += 1
            contexts[(r["db_id"], r["context"])].append(r)

        for db, splits in split_of_db.items():
            if len(splits) > 1:
                self.fail(db, f"database in two splits: {splits}")
        for group, splits in split_of_group.items():
            if len(splits) > 1 and group != "real":
                self.fail(group, f"domain group in two splits: {splits}")
        for (question, _), n in seen.items():
            if n > 1:
                self.fail(question[:60], f"{n} identical (question, context) items")
        for r in rows:
            if r["variant"] in PAIRED:
                twins = [t for t in contexts[(r["db_id"], r["context"])] if t["label"] == "ANSWERABLE"]
                if len(twins) != 1 or twins[0]["variant"] != f"pair_{r['variant']}" or twins[0]["pair_id"] != r["pair_id"]:
                    self.fail(r["id"], f"needs exactly one ANSWERABLE twin, found {[t['id'] for t in twins]}")
        negatives = collections.Counter(r["pair_id"] for r in rows if r["variant"] in PAIRED)
        for r in rows:
            if r["variant"].startswith("pair_") and negatives[r["pair_id"]] != 1:
                self.fail(r["id"], "a paired control without its negative item")


def token_lengths(rows):
    tok = common.load_tokenizer("qwen15")
    end = common.end_of_turn(tok)
    return [len(common.prompt_ids(tok, common.messages(r)))
            + len(tok(common.target(r) + end, add_special_tokens=False)["input_ids"]) for r in rows]


def label_mix(rows):
    """How many base questions show each set of labels: a question seen with one label only is a possible cue."""
    labels = collections.defaultdict(set)
    for r in rows:
        labels[r["base_id"]].add(r["reason"] or r["label"])
    return collections.Counter(" + ".join(sorted(v)) for v in labels.values())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", default=str(common.ROOT / "Data" / "processed" / "suff_v1.jsonl"))
    ap.add_argument("--specs", default=str(common.ROOT / "Data" / "raw" / "specs"))
    ap.add_argument("--no-tokenizer", action="store_true")
    args = ap.parse_args()

    rows = common.load_jsonl(args.data)
    specs = {p.stem: spec_lib.load_spec(p) for p in Path(args.specs).glob("*.json")}
    checker = Checker(specs)
    checker.check(rows)
    print(f"{len(rows)} items, {len({r['db_id'] for r in rows})} databases")
    for split in sorted({r["split"] for r in rows}):
        part = [r for r in rows if r["split"] == split]
        c = collections.Counter(r["reason"] or r["label"] for r in part)
        print(f"  {split}: {len(part)} items, " + ", ".join(f"{k} {v} ({v / len(part):.0%})" for k, v in c.most_common()))
    print("label mix per base question:")
    for mix, n in label_mix(rows).most_common():
        print(f"  {n:>4}  {mix}")
    if not args.no_tokenizer:
        lengths = token_lengths(rows)
        for split in sorted({r["split"] for r in rows}):
            longest = max(n for r, n in zip(rows, lengths) if r["split"] == split)
            limit = REAL_MAX_TOKENS if split == "real" else MAX_TOKENS
            print(f"longest prompt + answer in {split}: {longest} tokens (limit {limit})")
        for r, n in zip(rows, lengths):
            limit = REAL_MAX_TOKENS if r["split"] == "real" else MAX_TOKENS
            if n > limit:
                checker.fail(r["id"], f"{n} tokens, over {limit}")
    if checker.failures:
        print(f"{len(checker.failures)} FAILURES")
        for line in checker.failures[:40]:
            print("  ", line)
        sys.exit(1)
    print("all checks passed")


if __name__ == "__main__":
    main()
