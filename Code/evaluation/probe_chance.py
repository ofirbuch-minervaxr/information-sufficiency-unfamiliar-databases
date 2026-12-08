"""What a probe with no information would score (a diagnostic beside Gate G1; the gate itself is unchanged).

Gate G1 compares the probes with the majority baseline. Macro-F1 rewards any answer in a rare class, so a guesser that
knows nothing already beats the majority label. This script measures that: it shuffles each probe's own answers across
the items of a set, many times, and scores them. A probe has found something only if it beats its own shuffles.
A second null shuffles inside each database only, so that "which database is this" does not count as information.

Usage (from the repository root, after probe_baselines.py):
  python Code/evaluation/probe_chance.py [--sets val,test] [--shuffles 5000]
Writes Results/metrics/probe_chance.json
"""
import argparse
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "utils"))
import common  # noqa: E402
import metrics  # noqa: E402

PROBES = ("b1-question", "b1-context", "b1-length")


def macro3(gold, pred):
    """Macro-F1 over the three outcomes, from two integer arrays (0, 1, 2)."""
    table = np.bincount(3 * gold + pred, minlength=9).reshape(3, 3)
    totals = table.sum(0) + table.sum(1)
    return float(np.mean(2 * table.diagonal() / np.where(totals, totals, 1)))


def shuffled(gold, pred, groups, times, rng):
    """Scores of the same answers, moved around inside each group."""
    scores = np.empty(times)
    moved = pred.copy()
    for k in range(times):
        for index in groups:
            moved[index] = rng.permutation(pred[index])
        scores[k] = macro3(gold, moved)
    return scores


def describe(value, scores):
    return {"mean": round(float(scores.mean()), 4), "percentile_95": round(float(np.percentile(scores, 95)), 4),
            "p_value": round(float((1 + np.sum(scores >= value - 1e-12)) / (1 + len(scores))), 4)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sets", default="val,test")
    ap.add_argument("--shuffles", type=int, default=5000)
    args = ap.parse_args()

    outcome = {k: n for n, k in enumerate(metrics.THREE)}
    result = {"shuffles": args.shuffles, "data_sha256": common.sha256_file(common.DATA), "sets": {}}
    for set_name in args.sets.split(","):
        rows, source_set = common.load_set(set_name)
        gold = np.array([outcome[metrics.three(metrics.gold_fine(r))] for r in rows])
        by_database = defaultdict(list)
        for n, r in enumerate(rows):
            by_database[r["db_id"]].append(n)
        everything = [np.arange(len(rows))]
        inside = [np.array(index) for index in by_database.values()]
        shares = np.bincount(gold, minlength=3) / len(gold)
        majority = macro3(gold, np.full(len(gold), int(shares.argmax())))
        entry = {"items": len(rows), "majority_macro3": round(majority, 4),
                 "guessing_in_the_gold_proportions": round(1 / 3, 4), "probes": {}}
        for name in PROBES:
            preds = {p["id"]: p["scored"] for p in common.load_jsonl(
                common.ROOT / "Results" / "predictions" / f"{name}.{source_set}.jsonl")}
            pred = np.array([outcome[metrics.three(preds[r["id"]])] for r in rows])
            value = macro3(gold, pred)
            rng = np.random.default_rng(0)
            entry["probes"][name] = {
                "macro3": round(value, 4),
                "answers": {metrics.THREE[k]: n for k, n in sorted(Counter(pred.tolist()).items())},
                "shuffled": describe(value, shuffled(gold, pred, everything, args.shuffles, rng)),
                "shuffled_inside_database": describe(value, shuffled(gold, pred, inside, args.shuffles, rng)),
            }
        result["sets"][set_name] = entry
        print(f"[{set_name}] majority {entry['majority_macro3']:.3f}; guessing in the gold proportions 0.333")
        for name, p in entry["probes"].items():
            print(f"  {name:12s} {p['macro3']:.3f} | shuffled {p['shuffled']['mean']:.3f} "
                  f"(95th {p['shuffled']['percentile_95']:.3f}, p={p['shuffled']['p_value']}) | inside database "
                  f"{p['shuffled_inside_database']['mean']:.3f} (p={p['shuffled_inside_database']['p_value']})")
    common.write_json(common.ROOT / "Results" / "metrics" / "probe_chance.json", result)


if __name__ == "__main__":
    main()
