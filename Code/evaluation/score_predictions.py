"""Scores that need no GPU: the tuned threshold (B2t), replies of Claude judges (B4), re-scoring a set.

Usage (from the repository root):
  python Code/evaluation/score_predictions.py b2t --source b2-zero-qwen15 --name b2t-qwen15 --sets val,test
  python Code/evaluation/score_predictions.py replies --name b4-claude-sonnet --set subset150 \
      --map Results/experiment_logs/b4/map.json --replies "Results/experiment_logs/b4/reply_*.txt"
  python Code/evaluation/score_predictions.py rescore --name t1-seed1 --sets subset150
  python Code/evaluation/score_predictions.py review --name b4-claude-sonnet --set subset150

b2t      tune a threshold on p(ANSWERABLE) on validation (highest macro-F1 over the 3 outcomes), then apply it to
         every set: ANSWERABLE when p reaches the threshold, else the most likely of the other three labels.
replies  read judge replies (one JSON object per item, keyed by an anonymous "jid") and score them as generated
         answers. An item without a readable reply is INVALID.
rescore  compute the metrics of a set from stored predictions (for example the 150-item subset of the test split).
review   write the items where a judge disagrees with the construction label to Results/label_review.md.
"""
import argparse
import glob
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "utils"))
import common  # noqa: E402
import metrics  # noqa: E402

RESULTS = common.ROOT / "Results"


def decide(probs, threshold):
    """ANSWERABLE when its probability reaches the threshold, else the most likely other label."""
    if probs["ANSWERABLE"] >= threshold:
        return "ANSWERABLE"
    return max((k for k in metrics.FINE if k != "ANSWERABLE"), key=probs.get)


def tune_threshold(rows, preds):
    """(threshold, macro-F1): the threshold on p(ANSWERABLE) with the highest macro-F1 over the 3 outcomes.

    Ties keep the strictest threshold. Use validation rows only."""
    by_id = {p["id"]: p for p in preds}
    gold = [metrics.gold_fine(r) for r in rows]
    probs = [by_id[r["id"]]["probs"] for r in rows]
    best_t, best_score = None, -1.0
    for t in sorted({p["ANSWERABLE"] for p in probs} | {0.0, 1.0 + 1e-9}, reverse=True):
        score = metrics.summary(gold, [decide(p, t) for p in probs])["macro3"]
        if score > best_score + 1e-12:
            best_t, best_score = t, score
    return best_t, best_score


def read_replies(texts, jid_map):
    """(one prediction per item of the map, number of items that got a readable reply)."""
    found = {}
    for text in texts:
        for obj in common.json_objects(text, "jid"):
            item_id = jid_map.get(str(obj.get("jid")))
            if item_id and "label" in obj:
                found[item_id] = obj
    preds = []
    for item_id in jid_map.values():
        obj = found.get(item_id, {})
        preds.append({"id": item_id, "generated": metrics.fine(obj.get("label"), obj.get("reason")),
                      "label": obj.get("label"), "reason": obj.get("reason"),
                      "missing": str(obj.get("missing") or "")})
    return preds, len(found)


def predictions_path(name, set_name):
    return RESULTS / "predictions" / f"{name}.{set_name}.jsonl"


def save(name, set_name, rows, preds, label_key, run):
    """Write the metrics of one method on one set and print its line."""
    result = metrics.evaluate(rows, preds, label_key=label_key)
    result["run"] = dict(run, name=name, set=set_name, commit=common.git_commit(), date=date.today().isoformat())
    common.write_json(RESULTS / "metrics" / f"{name}.{set_name}.json", result)
    print(metrics.line(f"{name} [{set_name}]", result))


def source_run(name, source_set):
    """Model, revision and settings recorded when the predictions were made."""
    path = RESULTS / "metrics" / f"{name}.{source_set}.json"
    return common.read_json(path).get("run", {}) if path.exists() else {}


def b2t(args):
    val_rows, val_set = common.load_set("val")
    threshold, score = tune_threshold(val_rows, common.load_jsonl(predictions_path(args.source, val_set)))
    print(f"threshold {threshold:.6f}, chosen on validation (macro-F1 {score:.3f})")
    for set_name in args.sets.split(","):
        rows, source_set = common.load_set(set_name)
        preds = common.load_jsonl(predictions_path(args.source, source_set))
        for p in preds:
            p["scored"] = decide(p["probs"], threshold)
        common.write_jsonl(predictions_path(args.name, source_set), preds)
        save(args.name, set_name, rows, preds, "scored", dict(
            source_run(args.source, source_set), source=args.source, threshold=threshold, tuned_on="val",
            predictions=common.rel(predictions_path(args.name, source_set))))


def replies(args):
    rows, _ = common.load_set(args.set)
    jid_map = common.read_json(args.map)
    unknown = {r["id"] for r in rows} - set(jid_map.values())
    if unknown:
        raise SystemExit(f"{len(unknown)} items of {args.set} are not in the map, e.g. {sorted(unknown)[:3]}")
    files = sorted(f for pattern in args.replies for f in glob.glob(pattern))
    if not files:
        raise SystemExit(f"no reply files match {args.replies}")
    preds, found = read_replies([Path(f).read_text(encoding="utf-8") for f in files], jid_map)
    print(f"{found} of {len(jid_map)} items have a readable reply in {len(files)} files")
    common.write_jsonl(predictions_path(args.name, args.set), preds)
    save(args.name, args.set, rows, preds, "generated", {
        "model": args.model, "reply_files": len(files), "map": common.rel(args.map),
        "predictions": common.rel(predictions_path(args.name, args.set))})


def rescore(args):
    for set_name in args.sets.split(","):
        rows, source_set = common.load_set(set_name)
        preds = common.load_jsonl(predictions_path(args.name, source_set))
        label_key = "scored" if all("scored" in p for p in preds) else "generated"
        save(args.name, set_name, rows, preds, label_key, source_run(args.name, source_set))


def disagreements(rows, preds):
    """(row, prediction) where the judge's label is not the one construction gave; three-outcome differences first."""
    by_id = {p["id"]: p for p in preds}
    found = []
    for row in rows:
        pred = by_id.get(row["id"], {})
        gold, got = metrics.gold_fine(row), pred.get("generated") or metrics.INVALID
        if gold != got:
            found.append((row, pred, gold, got))
    return sorted(found, key=lambda x: (metrics.three(x[2]) == metrics.three(x[3]), x[0]["id"]))


def kept_decisions(path):
    """item id -> what a person already wrote on its "Decision" line, so that a rerun does not erase it."""
    if not path.exists():
        return {}
    out, item = {}, None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## ") and " · " in line:
            item = line.split(" · ", 1)[1].strip()
        elif line.startswith("Decision:") and item:
            out[item] = line[len("Decision:"):].strip()
    return out


def review(args):
    rows, _ = common.load_set(args.set)
    preds = common.load_jsonl(predictions_path(args.name, args.set))
    found = disagreements(rows, preds)
    path = RESULTS / "label_review.md"
    decisions = kept_decisions(path)
    outcome = sum(metrics.three(g) != metrics.three(p) for _, _, g, p in found)
    lines = ["# Label review", "",
             f"Items of `{args.set}` where `{args.name}` disagrees with the label that construction gave: "
             f"{len(found)} of {len(rows)} ({outcome} differ in the outcome, {len(found) - outcome} only in the reason "
             "for NOT_ANSWERABLE).", "",
             "**For a person to decide.** Open an item, read what the judge was shown, and write on its `Decision:` line "
             "one of: `construction` (the label is right), `judge` (the judge is right), `unclear`. "
             "No label is changed by any script.", ""]
    for n, (row, pred, gold, got) in enumerate(found, start=1):
        lines += [f"## {n} · {row['id']}", "",
                  f"**Question:** {row['question']}", "",
                  f"- Construction: **{gold}**" + (f" ({row['missing_text']})" if row.get("missing_text") else ""),
                  f"- Judge: **{got}**" + (f" ({pred['missing']})" if pred.get("missing") else ""), "",
                  f"Decision: {decisions.get(row['id'], '')}".rstrip(), "",
                  "<details><summary>What the judge was shown</summary>", "", "```text", row["context"], "```", "",
                  "</details>", ""]
    path.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"{len(found)} of {len(rows)} items differ ({outcome} in the outcome) -> {common.rel(path)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("b2t")
    p.add_argument("--source", required=True, help="method whose label probabilities are re-used")
    p.add_argument("--name", required=True)
    p.add_argument("--sets", default="val,test")
    p.set_defaults(run=b2t)
    p = sub.add_parser("replies")
    p.add_argument("--name", required=True)
    p.add_argument("--set", default="subset150")
    p.add_argument("--map", required=True, help="JSON object: jid -> item id")
    p.add_argument("--replies", nargs="+", required=True, help="reply files or glob patterns")
    p.add_argument("--model", default="claude-sonnet")
    p.set_defaults(run=replies)
    p = sub.add_parser("rescore")
    p.add_argument("--name", required=True)
    p.add_argument("--sets", default="subset150")
    p.set_defaults(run=rescore)
    p = sub.add_parser("review")
    p.add_argument("--name", default="b4-claude-sonnet", help="judge whose disagreements are listed")
    p.add_argument("--set", default="subset150")
    p.set_defaults(run=review)
    args = ap.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
