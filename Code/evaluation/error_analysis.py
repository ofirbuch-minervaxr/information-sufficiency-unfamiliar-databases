"""Error analysis (build plan Step 13).

Usage (from the repository root):
  python Code/evaluation/error_analysis.py breakdown --names t1-seed1,b3-fewshot-qwen15 --set test
      where the errors are: by variant, role of the removed column, domain, author model, context length, and by pair
  python Code/evaluation/error_analysis.py sample --names t1-seed1,b3-fewshot-qwen15 --n 40
      random errors to read (Results/error_reading/<name>.md), and a sheet of 20 per person with no causes filled in
      (Data/audit/errors_<rater>.csv)
  python Code/evaluation/error_analysis.py table
      Results/error_analysis.md from Results/error_categories.json:
      {"categories": [{"key", "name", "why", "effect", "fix"}],
       "assigned": {"<method>": {"<item id>": "<category key>"}}}
      Human sheets that are filled in are compared with these assignments.
"""
import argparse
import collections
import csv
import random
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "utils"))
import common  # noqa: E402
import metrics  # noqa: E402

RESULTS = common.ROOT / "Results"
AUDIT = common.ROOT / "Data" / "audit"
RATERS = ("ofir", "gilad")


def predictions(name, set_name):
    path = RESULTS / "predictions" / f"{name}.{set_name}.jsonl"
    return {p["id"]: p for p in common.load_jsonl(path)}


def decided(p):
    return p.get("scored") or p.get("generated") or metrics.INVALID


def wrong(row, p):
    """An error of the 3-outcome decision (the headline)."""
    return metrics.three(decided(p)) != metrics.three(metrics.gold_fine(row))


def rate_table(rows, preds, key):
    groups = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        g = groups[key(r)]
        g[0] += wrong(r, preds[r["id"]])
        g[1] += 1
    return {str(k): {"errors": v[0], "n": v[1], "rate": v[0] / v[1]} for k, v in sorted(groups.items(), key=lambda x: str(x[0]))}


def pair_table(rows, preds):
    out = collections.Counter()
    for negative, control in metrics.pairs(rows).values():
        a, b = not wrong(negative, preds[negative["id"]]), not wrong(control, preds[control["id"]])
        out[(negative["variant"], "both right" if a and b else "only the removal noticed" if a
             else "only the control right" if b else "both wrong")] += 1
    table = collections.defaultdict(dict)
    for (variant, outcome), n in out.items():
        table[variant][outcome] = n
    return dict(table)


def breakdown(args):
    rows, source = common.load_set(args.set)
    lengths = sorted(len(r["context"]) for r in rows)
    cuts = statistics.quantiles(lengths, n=4)

    def quarter(r):
        k = sum(len(r["context"]) > c for c in cuts)
        return ["1 shortest", "2", "3", "4 longest"][k]

    out = {"set": args.set}
    for name in args.names.split(","):
        preds = predictions(name, source)
        gold = [metrics.gold_fine(r) for r in rows]
        out[name] = {
            "errors": sum(wrong(r, preds[r["id"]]) for r in rows), "n": len(rows),
            "confusion": metrics.summary(gold, [decided(preds[r["id"]]) for r in rows])["confusion"],
            "by_variant": rate_table(rows, preds, lambda r: r["variant"]),
            "by_role_of_removed": rate_table([r for r in rows if (r.get("removed") or {}).get("role")], preds,
                                             lambda r: f"{r['variant']} / {r['removed']['role']}"),
            "by_domain_group": rate_table(rows, preds, lambda r: r["domain_group"]),
            "by_database": rate_table(rows, preds, lambda r: r["db_id"]),
            "by_author_model": rate_table(rows, preds, lambda r: r["author_model"]),
            "by_context_length": rate_table(rows, preds, quarter),
            "pairs": pair_table(rows, preds),
        }
        top = sorted(out[name]["by_variant"].items(), key=lambda x: -x[1]["errors"])[:3]
        print(f"{name}: {out[name]['errors']}/{len(rows)} errors; most in " +
              ", ".join(f"{v} {d['errors']}/{d['n']}" for v, d in top))
    common.write_json(RESULTS / f"error_breakdown.{args.set}.json", out)


def show(row, p):
    return "\n".join([
        f"## `{row['id']}` ({row['variant']})",
        f"**Question:** {row['question']}",
        f"**True:** {row['reason'] or row['label']}" + (f" (missing: {row['missing_text']})" if row["missing_text"] else ""),
        f"**Predicted:** {decided(p)}" + (f" | generated: `{p.get('reply', '').strip()[:300]}`" if p.get("reply") else ""),
        "", "```", row["context"], "```", ""])


def sample(args):
    rows, source = common.load_set("test")
    names = args.names.split(",")
    rng = random.Random(13)
    chosen = {}
    for name in names:
        preds = predictions(name, source)
        errors = [r for r in rows if wrong(r, preds[r["id"]])]
        chosen[name] = rng.sample(errors, min(args.n, len(errors)))
        path = RESULTS / "error_reading" / f"{name}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"# {len(chosen[name])} random errors of {name} on the test split\n\n"
                        + "\n".join(show(r, preds[r["id"]]) for r in chosen[name]), encoding="utf-8", newline="\n")
        print(f"{len(chosen[name])} of {len(errors)} errors -> {common.rel(path)}")
    AUDIT.mkdir(parents=True, exist_ok=True)
    first = names[0]
    preds = predictions(first, source)
    for k, rater in enumerate(RATERS):
        path = AUDIT / f"errors_{rater}.csv"
        if path.exists():
            print(f"{common.rel(path)} exists and is left alone")
            continue
        part = chosen[first][k * 20:(k + 1) * 20]
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["id", "cause", "question", "true", "predicted", "context"])
            for r in part:
                writer.writerow([r["id"], "", r["question"], r["reason"] or r["label"], decided(preds[r["id"]]),
                                 r["context"]])
        print(f"{len(part)} errors of {first} for {rater} -> {common.rel(path)}")


def table(args):
    spec = common.read_json(RESULTS / "error_categories.json")
    categories = {c["key"]: c for c in spec["categories"]}
    rows, source = common.load_set("test")
    by_id = {r["id"]: r for r in rows}
    methods = list(spec["assigned"])
    counts = {m: collections.Counter(spec["assigned"][m].values()) for m in methods}
    lines = ["# Error analysis", "", "Causes assigned to a random sample of test errors (3-outcome decision). "
             "Written by `Code/evaluation/error_analysis.py table` from `Results/error_categories.json`.", "",
             "| Category | " + " | ".join(f"{m} (of {sum(counts[m].values())})" for m in methods)
             + " | Why it happens | Effect on the user | What would fix it |",
             "|---|" + "---|" * len(methods) + "---|---|---|"]
    ordered = sorted(categories, key=lambda k: -sum(counts[m][k] for m in methods))
    for key in ordered:
        c = categories[key]
        lines.append(f"| {c['name']} | " + " | ".join(str(counts[m][key]) for m in methods)
                     + f" | {c['why']} | {c['effect']} | {c['fix']} |")
    lines += ["", "## Three examples of each", ""]
    first = methods[0]
    preds = {m: predictions(m, source) for m in methods}
    for key in ordered:
        lines.append(f"### {categories[key]['name']}")
        examples = [(m, i) for m in methods for i, k in spec["assigned"][m].items() if k == key]
        examples.sort(key=lambda x: x[0] != first)
        for m, item_id in examples[:3]:
            r = by_id[item_id]
            lines.append(f"- `{item_id}` ({r['variant']}): \"{r['question']}\" True {r['reason'] or r['label']}, "
                         f"{m} said {decided(preds[m][item_id])}.")
        lines.append("")
    agreement = {}
    for rater in RATERS:
        path = AUDIT / f"errors_{rater}.csv"
        if not path.exists():
            continue
        with open(path, encoding="utf-8-sig", newline="") as f:
            filled = {r["id"]: r["cause"].strip() for r in csv.DictReader(f) if r["cause"].strip()}
        if filled:
            mine = spec["assigned"].get(first, {})
            both = [i for i in filled if i in mine]
            agreement[rater] = {"labelled": len(filled),
                                "same_category": sum(filled[i].lower() == mine[i].lower() for i in both),
                                "compared": len(both)}
    if agreement:
        lines += ["## Causes assigned by the team", ""] + [
            f"- {rater}: {a['labelled']} labelled; same category as the agent's in {a['same_category']} of "
            f"{a['compared']}." for rater, a in agreement.items()] + [""]
    common.write_json(RESULTS / "error_analysis_counts.json",
                      {"counts": {m: dict(c) for m, c in counts.items()}, "human": agreement})
    (RESULTS / "error_analysis.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"{len(categories)} categories -> Results/error_analysis.md")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("breakdown")
    p.add_argument("--names", required=True)
    p.add_argument("--set", default="test")
    p.set_defaults(run=breakdown)
    p = sub.add_parser("sample")
    p.add_argument("--names", required=True)
    p.add_argument("--n", type=int, default=40)
    p.set_defaults(run=sample)
    p = sub.add_parser("table")
    p.set_defaults(run=table)
    args = ap.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
