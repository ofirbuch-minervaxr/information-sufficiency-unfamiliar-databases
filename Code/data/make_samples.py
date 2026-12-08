"""20 readable examples of the data (course layout): Data/samples/samples.jsonl and Data/samples/README.md.

Usage (from the repository root):  python Code/data/make_samples.py
Taken from the test split with a fixed choice: every variant in turn, a new database each time where possible.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "utils"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evaluation"))
import common  # noqa: E402
import metrics  # noqa: E402

OUT = common.ROOT / "Data" / "samples"
HOW_MANY = 20


def choose(rows, how_many=HOW_MANY):
    by_variant = {}
    for r in sorted(rows, key=lambda r: r["id"]):
        by_variant.setdefault(r["variant"], []).append(r)
    picked, used, ids = [], {}, set()
    while len(picked) < how_many:
        before = len(picked)
        for variant in sorted(by_variant):
            free = [r for r in by_variant[variant] if r["id"] not in ids]
            if not free or len(picked) == how_many:
                continue
            best = min(free, key=lambda r: used.get(r["db_id"], 0))
            picked.append(best)
            ids.add(best["id"])
            used[best["db_id"]] = used.get(best["db_id"], 0) + 1
        if len(picked) == before:
            break
    return picked


def main():
    picked = choose(common.load_jsonl(common.DATA, "test"))
    OUT.mkdir(parents=True, exist_ok=True)
    common.write_jsonl(OUT / "samples.jsonl", picked)
    lines = ["# Samples", "", f"{len(picked)} items of the test split, written by `Code/data/make_samples.py`. The full "
             "data is in `Data/processed/suff_v1.jsonl`.", "",
             "| Item | Variant | Question | Label |", "|---|---|---|---|"]
    lines += [f"| {r['id']} | {r['variant']} | {r['question']} | {metrics.gold_fine(r)} |" for r in picked]
    for r in picked:
        lines += ["", f"## {r['id']}", "", f"Variant `{r['variant']}`.", "", f"> {r['question']}", "", "```json",
                  common.target(r), "```", "", "<details><summary>Description shown to the model</summary>", "",
                  "```text", r["context"], "```", "", "</details>"]
    (OUT / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"Data/samples: {len(picked)} items")


if __name__ == "__main__":
    main()
