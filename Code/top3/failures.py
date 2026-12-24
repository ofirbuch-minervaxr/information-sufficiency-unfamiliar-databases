"""Why does the existing model fail? Sorts its wrong answers by type and lists them for reading.

Usage (from the repository root):
  python Code/top3/failures.py --set test
Writes Results/top3/<set>/failures.jsonl (every wrong answer with its first, automatic type) and failures_counts.json.
A type decided by reading the answer goes into failures_read.json ({question id: [type, one short reason]}) and wins.
"""
import argparse
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import core  # noqa: E402
import common  # noqa: E402
import evaluate  # noqa: E402
import spec_lib  # noqa: E402

TYPES = {
    "one_of_two_meanings": "The question has two meanings; the model gave one and did not say so",
    "ignored_the_note": "A note settles the meaning, but the model answered the other one",
    "did_not_run": "The query did not run",
    "wrong_column": "Another table or column than the question needs",
    "added_condition": "A condition the question does not ask for",
    "wrong_logic": "The right columns, but a wrong condition, unit or calculation",
    "gold_error": "The stored right answer is itself wrong or arguable",
}


def names_used(sql, spec):
    """Table and column names in a query, and the columns of its WHERE part; text in quotes does not count."""
    plain = re.sub(r"'[^']*'", "''", sql).lower()
    words = set(re.findall(r"\w+", plain))
    columns = {c["name"].lower() for t in spec["tables"] for c in t["columns"]}
    where = " ".join(re.findall(r"\bwhere\b(.*?)(?=\bgroup by\b|\border by\b|\blimit\b|\bunion\b|$)", plain, re.S))
    return ({t["name"].lower() for t in spec["tables"]} & words, columns & words,
            columns & set(re.findall(r"\w+", where)))


def keys(spec):
    out = {c["name"].lower() for t in spec["tables"] for c in t["columns"] if c.get("pk")}
    return out | {x.split(".")[1].lower() for pair in spec.get("foreign_keys", []) for x in pair}


def ruled_out(item, spec):
    """The meanings that a note has ruled out for a settled question."""
    pair = next((a for a in spec["ambiguous"] if a["id"] == item["id"].split(":")[1]), None)
    right = {g["sql"] for g in item["gold"]}
    return [{"meaning": r["gloss"], "sql": r["sql"]} for r in pair["readings"] if r["sql"] not in right] if item["kind"] == "settled" and pair else []


def first_type(item, sql, error, hit, spec, checker):
    """The automatic type: a first guess that a reader can correct."""
    if hit and item["kind"] == "two_meanings":
        return "one_of_two_meanings"
    if error:
        return "did_not_run"
    other = ruled_out(item, spec)
    if other and checker.hits({**item, "id": item["id"] + ":other", "gold": other}, sql)[0]:
        return "ignored_the_note"
    skip = keys(spec)
    _, used, used_where = names_used(sql, spec)
    best = None
    for g in item["gold"]:
        _, need, need_where = names_used(g["sql"], spec)
        missing, extra = need - used - skip, used_where - need - skip
        if best is None or len(missing) + len(extra) < len(best[0]) + len(best[1]):
            best = (missing, extra)
    if best[0]:
        return "wrong_column"
    return "added_condition" if best[1] else "wrong_logic"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--set", default="test")
    ap.add_argument("--config", default=str(HERE / "config.json"))
    args = ap.parse_args()
    cfg, folder = common.read_json(args.config), core.RESULTS / args.set
    items, dbs = core.load_items(args.set), core.Databases()
    checker = evaluate.Checker(dbs)
    shown = evaluate.shown_by_model(folder, cfg["existing"]["model"], "one_answer", 1)
    read_path = folder / "failures_read.json"
    read = common.read_json(read_path) if read_path.exists() else {}
    rows = []
    for i in items:
        sql = shown[i["id"]][0]
        result, error = dbs.run(i, sql) if sql else (None, "no SQL in the reply")
        hits, simple = checker.hits(i, sql)
        if len(hits) == len(i["gold"]):
            continue
        spec = spec_lib.load_spec(common.spec_path(i["db_id"]))
        guess = first_type(i, sql or "", error, bool(hits), spec, checker)
        kind, why = read.get(i["id"], [guess, ""])
        rows.append({"id": i["id"], "kind": i["kind"], "question": i["question"], "type": kind, "automatic_type": guess,
                     "why": why, "lucky_on_the_real_rows": bool(simple) and not hits, "sql": sql, "error": error,
                     "result": core.preview(result) if result is not None else None, "right": i["gold"]})
    common.write_jsonl(folder / "failures.jsonl", rows)
    counts = {k: Counter(r["type"] for r in rows if r["kind"] == k) for k in ("clear", "settled", "two_meanings")}
    out = {"questions": len(items), "not_fully_answered": len(rows), "read_by_hand": sum(r["id"] in read for r in rows),
           "types": {t: {"meaning": text, "all": sum(c[t] for c in counts.values()), **{k: c[t] for k, c in counts.items()}}
                     for t, text in TYPES.items()}}
    common.write_json(folder / "failures_counts.json", out)
    print(f"{len(rows)} of {len(items)} questions not fully answered")
    for t, r in out["types"].items():
        print(f"  {r['all']:4d}  {t:22s} clear {r['clear']:3d}  settled {r['settled']:3d}  two meanings {r['two_meanings']:3d}")


if __name__ == "__main__":
    main()
