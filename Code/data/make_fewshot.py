"""The 4 examples of baseline B3, built from Code/utils/example_spec.json (a database that is in no split).

Usage:  python Code/data/make_fewshot.py     writes Code/configs/prompts/fewshot4.jsonl
One example per label (ANSWERABLE, AMBIGUOUS, UNDERSPECIFIED, NOT_PRESENT), each from a different question, in a
fixed order; the choice is deterministic.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "utils"))
import build_dataset  # noqa: E402
import common  # noqa: E402
import spec_lib  # noqa: E402

ORDER = ["drop_col", "full", "drop_doc", "ambiguous"]  # NOT_PRESENT, ANSWERABLE, UNDERSPECIFIED, AMBIGUOUS


def examples():
    spec = spec_lib.load_spec(common.UTILS / "example_spec.json")
    rows = build_dataset.DatabaseBuilder(spec, "fewshot").build()
    chosen, used = [], set()
    for variant in ORDER:
        row = next(r for r in rows if r["variant"] == variant and r["base_id"] not in used)
        used.add(row["base_id"])
        chosen.append({k: row[k] for k in ("id", "question", "context", "label", "reason", "missing_text")})
    return chosen


def main():
    path = common.CONFIGS / "prompts" / "fewshot4.jsonl"
    common.write_jsonl(path, examples())
    for r in common.load_jsonl(path):
        print(f"{r['reason'] or r['label']:<15} {r['question']}")


if __name__ == "__main__":
    main()
