"""B0 (no model) and B1 (artifact probes), and Gate G1 (build plan, sections 8.1 and Step 9).

B0   always ANSWERABLE; the most frequent fine label of the train split
B1   logistic regression that sees one cue only: the question (TF-IDF), the context (TF-IDF), or the two lengths.
     A probe that clearly beats the majority baseline has found a shortcut in the data.

Probes are fitted on the train split; C is chosen by 3-fold cross-validation over training databases, so validation
and test play no part in any choice. Writes Results/metrics/<name>.<set>.json and Results/predictions/<name>.<set>.jsonl.
With validation among the sets, the gate numbers go to Results/metrics/gate_g1.json.

Usage (from the repository root):
  python Code/evaluation/probe_baselines.py --sets val                        Gate G1
  python Code/evaluation/probe_baselines.py --sets val,test,subset150,real    the B0 and B1 rows of the results table
"""
import argparse
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "utils"))
import common  # noqa: E402
import metrics  # noqa: E402
import score_predictions  # noqa: E402

CANDIDATE_C = (1.0, 10.0, 100.0)
SEED = 0


def lengths(rows):
    """Numbers that describe size only."""
    return np.array([[len(r["question"]), len(re.findall(r"\w+", r["question"])), len(r["context"]),
                      r["context"].count("\n")] for r in rows], dtype=float)


def make_probe(kind, C):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import FunctionTransformer, StandardScaler
    if kind == "length":
        features = [FunctionTransformer(lengths), StandardScaler()]
    else:
        text = FunctionTransformer(lambda rows, key=kind: [r[key] for r in rows])
        features = [text, TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True)]
    return make_pipeline(*features, LogisticRegression(C=C, max_iter=5000, random_state=SEED))


def choose_c(kind, rows, labels):
    """The C with the best macro-F1 (3 outcomes) when whole training databases are held out."""
    from sklearn.model_selection import GroupKFold
    groups = [r["db_id"] for r in rows]
    folds = list(GroupKFold(n_splits=min(3, len(set(groups)))).split(rows, labels, groups))
    scores = {}
    for C in CANDIDATE_C:
        gold, pred = [], []
        for fit_index, held_index in folds:
            probe = make_probe(kind, C).fit([rows[i] for i in fit_index], [labels[i] for i in fit_index])
            pred += list(probe.predict([rows[i] for i in held_index]))
            gold += [labels[i] for i in held_index]
        scores[C] = metrics.summary(gold, pred)["macro3"]
    return max(scores, key=scores.get), scores


def probe_predictions(probe, rows):
    probs = probe.predict_proba(rows)
    out = []
    for r, row_probs in zip(rows, probs):
        by_label = dict(zip(probe.classes_, row_probs))
        full = {k: float(by_label.get(k, 0.0)) for k in metrics.FINE}
        out.append({"id": r["id"], "scored": max(full, key=full.get), "probs": {k: round(v, 6) for k, v in full.items()}})
    return out


def constant_predictions(label, rows):
    return [{"id": r["id"], "scored": label} for r in rows]


def gate_g1(results):
    """Gate G1 on validation: the question-only and context-only probes find no shortcut worth 5 points."""
    majority = results["b0-majority"]["macro3"]
    checks = {}
    for name in ("b1-question", "b1-context"):
        gain = results[name]["macro3"] - majority
        checks[f"{name} within 5 macro-F1 points of majority"] = {"value": round(100 * gain, 2), "limit": 5,
                                                                  "pass": bool(gain <= 0.05 + 1e-9)}
    ambiguous = results["b1-question"]["f1"]["AMBIGUOUS"]
    checks["b1-question F1 on AMBIGUOUS at most 0.55"] = {"value": round(ambiguous, 3), "limit": 0.55,
                                                          "pass": bool(ambiguous <= 0.55 + 1e-9)}
    return {"split": "val", "majority_macro3": majority, "checks": checks,
            "pass": all(c["pass"] for c in checks.values())}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sets", default="val", help="comma-separated: val, test, subset150, real")
    args = ap.parse_args()

    train = common.load_jsonl(common.DATA, "train")
    labels = [metrics.gold_fine(r) for r in train]
    majority = Counter(labels).most_common(1)[0][0]

    probes = {}
    for kind in ("question", "context", "length"):
        C, scores = choose_c(kind, train, labels)
        probes[f"b1-{kind}"] = (make_probe(kind, C).fit(train, labels), C, scores)
        print(f"b1-{kind}: C={C:g} (cross-validated macro-F1 " +
              ", ".join(f"{c:g}: {s:.3f}" for c, s in scores.items()) + ")")

    for set_name in args.sets.split(","):
        rows, source_set = common.load_set(set_name)
        results = {}
        runs = {"b0-always-answerable": (constant_predictions("ANSWERABLE", rows), {"rule": "always ANSWERABLE"}),
                "b0-majority": (constant_predictions(majority, rows), {"rule": f"always {majority}"})}
        for name, (probe, C, scores) in probes.items():
            runs[name] = (probe_predictions(probe, rows),
                          {"model": "TF-IDF logistic regression" if name != "b1-length" else "logistic regression",
                           "C": C, "cross_validation": {f"{c:g}": s for c, s in scores.items()},
                           "train_items": len(train), "data_sha256": common.sha256_file(common.DATA)})
        for name, (preds, run) in runs.items():
            path = score_predictions.predictions_path(name, source_set)
            if set_name == source_set:
                common.write_jsonl(path, preds)
            score_predictions.save(name, set_name, rows, preds, "scored", dict(run, predictions=common.rel(path)))
            results[name] = common.read_json(score_predictions.RESULTS / "metrics" / f"{name}.{set_name}.json")
        if set_name == "val":
            gate = gate_g1(results)
            common.write_json(score_predictions.RESULTS / "metrics" / "gate_g1.json", gate)
            print("Gate G1:", "PASS" if gate["pass"] else "FAIL")
            for name, check in gate["checks"].items():
                print(f"  {'ok ' if check['pass'] else 'NOT'} {name}: {check['value']} (limit {check['limit']})")


if __name__ == "__main__":
    main()
