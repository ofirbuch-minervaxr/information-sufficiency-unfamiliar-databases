"""Freeze the test split and write the success criteria before any model is run (build plan sections 6.3 and 8.3).

Usage (from the repository root):  python Code/evaluation/preregister.py
Writes Results/PREREGISTRATION.md and Results/preregistration.json. Commit and push both before any model run.
Running it again after the data changed is a re-freeze: say why in the build log (--reason "...").
"""
import argparse
import collections
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "utils"))
import common  # noqa: E402
import metrics  # noqa: E402

RESULTS = common.ROOT / "Results"
BASELINES = ["b2-zero-qwen15", "b2t-qwen15", "b3-fewshot-qwen15"]

CRITERIA = {
    "H1": "On the test split, macro-F1 over the 3 outcomes of T1 is at least 10 points above that of the reference "
          "baseline.",
    "H2": "On the test split, at the operating point that refuses 10% of answerable items, the false-sufficient rate of "
          "T1 is at most half that of the reference baseline. The 5% point is reported too.",
    "H3": "On the test split, the over-refusal rate of T1 is at most 5 points above that of the reference baseline.",
    "H4": "On the test split, the pair accuracy of T1 is at least 10 points above that of the reference baseline.",
    "H5": "On the real-database set, macro-F1 over the 3 outcomes of T1 is not below that of the reference baseline. "
          "The drop from synthetic to real is reported whatever it is.",
    "H6": "On the test split, T1 has a higher macro-F1 over the 3 outcomes than the panel of three, under the better of "
          "its two voting rules.",
    "H7": "Exploratory: under empty insistence the untrained model (zero-shot) drops more than 30% of the 'no' verdicts "
          "(AMBIGUOUS or NOT_ANSWERABLE) it first had right.",
}
DEFINITIONS = [
    "T1 is Qwen2.5-1.5B-Instruct with LoRA, seed 1, the adapter after the last epoch; seeds 2 and 3 are reported beside "
    "it, never instead of it.",
    "The reference baseline is whichever of " + ", ".join(BASELINES) + " has the highest test macro-F1 (3 outcomes): "
    "the hardest one to beat. The same baseline is used for H1 to H5.",
    "Local models are scored by the log-likelihood of the four fixed label continuations; Claude by its generated "
    "answer. An unreadable reply counts as wrong in every metric.",
    "Intervals are 95% bootstrap intervals over base questions. A criterion is judged on the point estimate, and the "
    "interval of the difference is printed beside it.",
    "Prompts are revised at most three times, on validation only, and are frozen before the test split is read.",
    "Every criterion is reported, passed or failed.",
]


def split_facts(rows):
    fine = collections.Counter(metrics.gold_fine(r) for r in rows)
    return {"items": len(rows), "databases": len({r["db_id"] for r in rows}),
            "base_questions": len({r["base_id"] for r in rows}), "labels": {k: fine[k] for k in metrics.FINE},
            "sha256": common.sha256_text(common.jsonl_text(rows))}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--reason", help="why the test split is frozen again")
    args = ap.parse_args()

    record_path = RESULTS / "preregistration.json"
    previous = common.read_json(record_path) if record_path.exists() else None
    record = {"date": date.today().isoformat(), "commit_before_freeze": common.git_commit(),
              "data": common.rel(common.DATA), "data_sha256": common.sha256_file(common.DATA),
              "splits": {s: split_facts(common.load_jsonl(common.DATA, s)) for s in ("train", "val", "test")}}
    if common.SUBSET.exists():
        record["subset150"] = {"items": len(common.read_json(common.SUBSET)["ids"]),
                               "sha256": common.sha256_file(common.SUBSET)}
    if common.REAL.exists():
        record["real"] = split_facts(common.load_jsonl(common.REAL))
    drops = common.ROOT / "Data" / "processed" / "necessity_drops.json"
    if drops.exists():
        d = common.read_json(drops)
        record["necessity_check"] = {"splits": d["splits"], "checked": sum(d["checked_by_variant"].values()),
                                     "dropped": sum(d["dropped_by_variant"].values())}
    history = list((previous or {}).get("history", []))
    if previous and previous["splits"]["test"]["sha256"] != record["splits"]["test"]["sha256"]:
        if not args.reason:
            raise SystemExit("the test split changed since it was frozen: give --reason")
        history.append({"date": previous["date"], "test_sha256": previous["splits"]["test"]["sha256"],
                        "replaced_because": args.reason})
    record["history"] = history
    record["criteria"] = CRITERIA
    record["definitions"] = DEFINITIONS
    common.write_json(record_path, record)

    t = record["splits"]["test"]
    lines = ["# Preregistration", "",
             f"Written {record['date']} by `Code/evaluation/preregister.py`, before any model was run.", "",
             "## Frozen test split", "",
             f"- SHA-256 of the test rows of `{record['data']}`: `{t['sha256']}`",
             f"- {t['items']} items, {t['base_questions']} base questions, {t['databases']} databases; "
             + ", ".join(f"{k} {v}" for k, v in t["labels"].items())]
    if "necessity_check" in record:
        n = record["necessity_check"]
        names = " and ".join({"val": "validation"}.get(s, s) for s in n["splits"].split(","))
        lines.append(f"- The solver check read {n['checked']} negative items of the {names} splits and removed "
                     f"{n['dropped']} of them; each removed item took its paired control with it.")
    if "subset150" in record:
        lines.append(f"- The fixed {record['subset150']['items']}-item subset for the large-model reference: "
                     f"`Data/processed/subset150.json` (SHA-256 `{record['subset150']['sha256'][:16]}...`).")
    if "real" in record:
        lines.append(f"- Real-database set: {record['real']['items']} items, SHA-256 `{record['real']['sha256']}`. "
                     "Questions written by the team are added later; each new version is logged.")
    lines.append("- After this commit a test label changes only by a human decision written in the build log; "
                 "the large-model score is then reported on the labels before and after the change.")
    for h in history:
        lines.append(f"- Earlier freeze of {h['date']} (`{h['test_sha256'][:16]}...`) replaced: "
                     f"{h['replaced_because']}")
    lines += ["", "## Success criteria", ""] + [f"- **{k}.** {v}" for k, v in CRITERIA.items()]
    lines += ["", "## How they are judged", ""] + [f"- {d}" for d in DEFINITIONS] + [""]
    (RESULTS / "PREREGISTRATION.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"test split {t['sha256']} ({t['items']} items) -> Results/PREREGISTRATION.md")


if __name__ == "__main__":
    main()
