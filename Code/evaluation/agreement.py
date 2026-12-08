"""Agreement check for the label rules (05_Label_Rules.md).

Usage:
  python Code/evaluation/agreement.py author_A.csv rater_B.csv [author_B.csv rater_A.csv ...]
  python Code/evaluation/agreement.py pages --set audit60 [--raters ofir,gilad]

The first form is the 30-item rule check: files come in (author, rater) pairs and are joined on the `id` column.
The second reads the label pages of Data/audit/ (answers_<rater>_<set>.csv): kappa between the raters, each rater
against the construction label, the disagreements (<set>_adjudication.csv: fill the `final` column) and, once `final`
is filled, the adjudicated labels. Results go to Results/metrics/agreement_<set>.json.
Labels: ANSWERABLE, AMBIGUOUS, NOT_ANSWERABLE.  Reasons (only for NOT_ANSWERABLE): UNDERSPECIFIED, NOT_PRESENT.
"""
import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "utils"))
import common  # noqa: E402
import metrics  # noqa: E402

AUDIT = common.ROOT / "Data" / "audit"

LABELS = ["ANSWERABLE", "AMBIGUOUS", "NOT_ANSWERABLE"]
YES = ("1", "Y", "YES", "TRUE")


def read(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return {r["id"].strip(): r for r in csv.DictReader(f) if (r.get("id") or "").strip()}


def norm(x):
    return (x or "").strip().upper()


def accuracy(pairs):
    return sum(a == b for a, b in pairs) / len(pairs) if pairs else float("nan")


def kappa(pairs):
    """Cohen's kappa for two raters."""
    n = len(pairs)
    if n == 0:
        return float("nan")
    po = sum(a == b for a, b in pairs) / n
    ca = Counter(a for a, _ in pairs)
    cb = Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in ca) / (n * n)
    return float("nan") if pe == 1 else (po - pe) / (1 - pe)


def main(argv):
    if len(argv) < 2 or len(argv) % 2:
        sys.exit(__doc__)
    rows, missing = [], []
    for i in range(0, len(argv), 2):
        authors, raters = read(argv[i]), read(argv[i + 1])
        for key, a in authors.items():
            r = raters.get(key)
            if r is None or not norm(r.get("rater_label")):
                missing.append(key)
                continue
            rows.append({
                "id": key,
                "a": norm(a.get("author_label")), "b": norm(r.get("rater_label")),
                "ar": norm(a.get("author_reason")), "br": norm(r.get("rater_reason")),
                "unsure": norm(a.get("author_unsure")) in YES or norm(r.get("rater_unsure")) in YES,
            })

    bad_labels = [x["id"] for x in rows if x["a"] not in LABELS or x["b"] not in LABELS]
    if bad_labels:
        print(f"WARNING: unknown label on {bad_labels[:10]} (use {', '.join(LABELS)})\n")

    pairs = [(x["a"], x["b"]) for x in rows]
    k = kappa(pairs)
    print(f"items compared: {len(rows)}   not rated yet: {len(missing)} {missing[:10]}")
    print(f"3-outcome agreement: {accuracy(pairs):.2f}   Cohen's kappa: {k:.2f}")
    sure = [(x["a"], x["b"]) for x in rows if not x["unsure"]]
    print(f"  without items flagged unsure ({len(sure)} left): agreement {accuracy(sure):.2f}, kappa {kappa(sure):.2f}")

    labels = sorted(set(LABELS) | {v for p in pairs for v in p})
    width = max(len(v) for v in labels)
    print("\nconfusion (rows = author's label, columns = rater's label)")
    print(" " * (width + 2) + "  ".join(f"{v[:6]:>6}" for v in labels))
    for a in labels:
        print(f"{a:<{width}}  " + "  ".join(f"{sum(1 for x, y in pairs if x == a and y == b):>6}" for b in labels))

    both_na = [x for x in rows if x["a"] == x["b"] == "NOT_ANSWERABLE"]
    reasons = [(x["ar"], x["br"]) for x in both_na]
    print(f"\nreason (UNDERSPECIFIED vs NOT_PRESENT) on items both called NOT_ANSWERABLE: "
          f"{len(both_na)} items, agreement {accuracy(reasons):.2f}")

    to_discuss = [x for x in rows if x["a"] != x["b"] or (x in both_na and x["ar"] != x["br"])]
    print(f"\nto discuss ({len(to_discuss)}):  id: author label/reason  vs  rater label/reason")
    for x in to_discuss:
        print(f"  {x['id']}: {x['a']}/{x['ar'] or '-'}  vs  {x['b']}/{x['br'] or '-'}" + ("   [unsure]" if x["unsure"] else ""))

    if k != k:  # NaN
        verdict = "kappa is undefined (every item had the same label): add variety"
    elif k >= 0.80:
        verdict = "strong: freeze the rules"
    elif k >= 0.60:
        verdict = "usable: fix the rules for each disagreement, then relabel those items"
    else:
        verdict = "weak: simplify the labels before generating data"
    print(f"\nverdict: {verdict}   (30 items is a sanity check, not a result)")


def read_answers(rater, set_name):
    """jid -> (fine label, unsure) from the downloaded CSV, or from the filled spreadsheet backup."""
    for name in (f"answers_{rater}_{set_name}.csv", f"sheet_{rater}_{set_name}.csv"):
        path = AUDIT / name
        if path.exists():
            with open(path, newline="", encoding="utf-8-sig") as f:
                rows = {r["jid"].strip(): r for r in csv.DictReader(f) if (r.get("label") or "").strip()}
            if rows:
                return {j: (metrics.fine(r["label"], r.get("reason")), norm(r.get("unsure")) in YES)
                        for j, r in rows.items()}
    return {}


def compare_pair(first, second):
    """Agreement and kappa on the 3 outcomes and on the 4 labels."""
    three = [(metrics.three(a), metrics.three(b)) for a, b in zip(first, second)]
    fine = list(zip(first, second))
    return {"n": len(fine), "agreement3": accuracy(three), "kappa3": kappa(three), "agreement4": accuracy(fine),
            "kappa4": kappa(fine)}


def final_labels(path):
    """jid -> label from the `final` column of an adjudication file."""
    if not path.exists():
        return {}
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = [r for r in csv.DictReader(f) if (r.get("final") or "").strip()]
    out = {}
    for r in rows:
        text = norm(r["final"])
        label = metrics.fine("NOT_ANSWERABLE", text) if text in ("UNDERSPECIFIED", "NOT_PRESENT") else metrics.fine(text, None)
        if label == metrics.INVALID:
            raise SystemExit(f"{path.name}: unknown final label '{r['final']}' for {r['jid']}")
        out[r["jid"]] = label
    return out


def pages(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True, choices=["audit60", "real60"])
    ap.add_argument("--raters", default="ofir,gilad")
    args = ap.parse_args(argv)
    jid_map = common.read_json(AUDIT / f"{args.set}_map.json")
    source = common.ROOT / common.read_json(AUDIT / f"{args.set}.json")["source"]
    records = {r["id"]: r for r in common.load_jsonl(source)}
    gold = {jid: metrics.gold_fine(records[i]) for jid, i in jid_map.items()}
    raters = {name: read_answers(name, args.set) for name in args.raters.split(",")}
    raters = {name: answers for name, answers in raters.items() if answers}
    if not raters:
        raise SystemExit(f"no filled answers in {common.rel(AUDIT)} yet")
    out = {"set": args.set, "items": len(jid_map), "labelled": {n: len(a) for n, a in raters.items()},
           "against_construction": {}, "by_variant": {}}
    for name, answers in raters.items():
        done = [j for j in jid_map if j in answers]
        out["against_construction"][name] = compare_pair([gold[j] for j in done], [answers[j][0] for j in done])
        for j in done:
            variant = records[jid_map[j]]["variant"]
            hits = out["by_variant"].setdefault(variant, [0, 0])
            hits[0] += metrics.three(answers[j][0]) == metrics.three(gold[j])
            hits[1] += 1
    names = list(raters)
    adjudication = AUDIT / f"{args.set}_adjudication.csv"
    final = final_labels(adjudication)
    if len(names) >= 2:
        a, b = raters[names[0]], raters[names[1]]
        both = [j for j in jid_map if j in a and j in b]
        out["between_raters"] = compare_pair([a[j][0] for j in both], [b[j][0] for j in both])
        sure = [j for j in both if not a[j][1] and not b[j][1]]
        out["between_raters_without_unsure"] = compare_pair([a[j][0] for j in sure], [b[j][0] for j in sure])
        to_discuss = [j for j in both if a[j][0] != b[j][0] or a[j][0] != gold[j]]
        with open(adjudication, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["jid", names[0], names[1], "construction", "final", "question"])
            for j in to_discuss:
                writer.writerow([j, a[j][0], b[j][0], gold[j], final.get(j, ""), records[jid_map[j]]["question"]])
        agreed = {jid_map[j]: a[j][0] for j in both if a[j][0] == b[j][0]}
        adjudicated = dict(agreed)
        adjudicated.update({jid_map[j]: label for j, label in final.items()})
        out["to_discuss"] = len(to_discuss)
        common.write_json(AUDIT / f"{args.set}_human_labels.json",
                          {"agreed": agreed, "adjudicated": adjudicated, "open": len(both) - len(adjudicated)})
    common.write_json(common.ROOT / "Results" / "metrics" / f"agreement_{args.set}.json", out)
    for name, c in out["against_construction"].items():
        print(f"{name} vs construction: n={c['n']} agreement(3)={c['agreement3']:.2f} kappa(3)={c['kappa3']:.2f}")
    if "between_raters" in out:
        c = out["between_raters"]
        print(f"between raters: n={c['n']} agreement(3)={c['agreement3']:.2f} kappa(3)={c['kappa3']:.2f} "
              f"kappa(4)={c['kappa4']:.2f}; to discuss: {out['to_discuss']} -> {common.rel(adjudication)}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["pages"]:
        pages(sys.argv[2:])
    else:
        main(sys.argv[1:])
