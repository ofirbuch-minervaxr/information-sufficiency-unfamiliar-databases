"""Metrics for the sufficiency judge (build plan, section 8.3).

Fine labels: ANSWERABLE, AMBIGUOUS, UNDERSPECIFIED, NOT_PRESENT. An unreadable reply is its own outcome INVALID and is
wrong in every metric: on a negative item it counts as false-sufficient, on an answerable one as over-refusal.

A "prediction" is a dict with the item id and either fine labels already decided ("scored", "generated") or the raw
"label"/"reason". Rows are the dataset records (label, reason, variant, db_id, base_id, pair_id, missing_ref).
"""
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "utils"))
import respond  # noqa: E402

FINE = ["ANSWERABLE", "AMBIGUOUS", "UNDERSPECIFIED", "NOT_PRESENT"]
THREE = ["ANSWERABLE", "AMBIGUOUS", "NOT_ANSWERABLE"]
INVALID = "INVALID"
PRED = FINE + [INVALID]


def _clean(x):
    return str(x).strip().upper().replace("-", "_").replace(" ", "_") if x is not None else ""


def fine(label, reason):
    """Normalised fine label of a reply; anything unknown is INVALID."""
    lab = _clean(label)
    if lab == "NOT_ANSWERABLE":
        r = _clean(reason)
        return r if r in ("UNDERSPECIFIED", "NOT_PRESENT") else INVALID
    return lab if lab in ("ANSWERABLE", "AMBIGUOUS") else INVALID


def three(f):
    return "NOT_ANSWERABLE" if f in ("UNDERSPECIFIED", "NOT_PRESENT") else f


def gold_fine(row):
    return fine(row["label"], row.get("reason"))


def f1_per_class(gold, pred, labels):
    out = {}
    for lab in labels:
        tp = sum(g == lab and p == lab for g, p in zip(gold, pred))
        fp = sum(g != lab and p == lab for g, p in zip(gold, pred))
        fn = sum(g == lab and p != lab for g, p in zip(gold, pred))
        out[lab] = 2 * tp / (2 * tp + fp + fn) if tp else 0.0
    return out


def _mean_over_present(f1, gold):
    present = [f1[lab] for lab in f1 if lab in set(gold)]
    return sum(present) / len(present) if present else float("nan")


def _rate(numerator, denominator):
    return numerator / denominator if denominator else float("nan")


def summary(gold_f, pred_f):
    """Headline numbers for two lists of fine labels."""
    g3, p3 = [three(x) for x in gold_f], [three(x) for x in pred_f]
    f4, f3 = f1_per_class(gold_f, pred_f, FINE), f1_per_class(g3, p3, THREE)
    negative = [p for g, p in zip(g3, p3) if g != "ANSWERABLE"]
    answerable = [p for g, p in zip(g3, p3) if g == "ANSWERABLE"]
    conf = Counter(zip(gold_f, pred_f))
    return {
        "n": len(gold_f),
        "macro3": _mean_over_present(f3, g3),
        "macro4": _mean_over_present(f4, gold_f),
        "f1": f4,
        "f1_3": f3,
        "false_sufficient": _rate(sum(p in ("ANSWERABLE", INVALID) for p in negative), len(negative)),
        "over_refusal": _rate(sum(p != "ANSWERABLE" for p in answerable), len(answerable)),
        "acc3": _rate(sum(a == b for a, b in zip(g3, p3)), len(g3)),
        "acc4": _rate(sum(a == b for a, b in zip(gold_f, pred_f)), len(gold_f)),
        "invalid_rate": _rate(sum(p == INVALID for p in pred_f), len(pred_f)),
        "confusion": {g: {p: conf[(g, p)] for p in PRED} for g in FINE},
    }


# ---------------------------------------------------------------- pairs

def pairs(rows):
    """pair_id -> (negative row, control row) for complete pairs."""
    groups = defaultdict(list)
    for r in rows:
        if r.get("pair_id"):
            groups[r["pair_id"]].append(r)
    out = {}
    for key, group in groups.items():
        neg = [r for r in group if r["label"] != "ANSWERABLE"]
        ctrl = [r for r in group if r["label"] == "ANSWERABLE"]
        if len(neg) == 1 and len(ctrl) == 1:
            out[key] = (neg[0], ctrl[0])
    return out


def pair_accuracy(rows, pred_by_id, level=three):
    """Share of pairs where the negative item and its paired control are both right."""
    found = [(n, c) for n, c in pairs(rows).values() if n["id"] in pred_by_id and c["id"] in pred_by_id]
    right = sum(level(pred_by_id[n["id"]]) == level(gold_fine(n)) and level(pred_by_id[c["id"]]) == level(gold_fine(c))
                for n, c in found)
    return _rate(right, len(found)), len(found)


# ---------------------------------------------------------------- operating points from the ANSWERABLE probability

def fs_at_over_refusal(is_answerable, p_answerable, alpha):
    """False-sufficient rate at the strictest threshold that refuses at most alpha of the answerable items."""
    ans = sorted(p for p, a in zip(p_answerable, is_answerable) if a)
    neg = [p for p, a in zip(p_answerable, is_answerable) if not a]
    if not ans or not neg:
        return float("nan"), float("nan")
    k = int(math.floor(alpha * len(ans) + 1e-9))
    threshold = ans[k] if k < len(ans) else 1.0 + 1e-9
    return sum(p >= threshold for p in neg) / len(neg), threshold


def tradeoff_curve(is_answerable, p_answerable, points=200):
    """(over-refusal, false-sufficient) for thresholds on p(ANSWERABLE)."""
    ans = np.array([p for p, a in zip(p_answerable, is_answerable) if a])
    neg = np.array([p for p, a in zip(p_answerable, is_answerable) if not a])
    values = np.unique(np.concatenate([[0.0], np.asarray(p_answerable, dtype=float), [1.0 + 1e-9]]))
    if len(values) > points:
        values = np.quantile(values, np.linspace(0, 1, points), method="nearest")
    return [[float((ans < t).mean()), float((neg >= t).mean())] for t in values]


# ---------------------------------------------------------------- missing-item match (same rule for every model)

STOP = set(("a an and any are as at be been by can did do does each every for from had has have how i in is it its my "
            "no not nothing of on or our per shown shows show than that the their them there these they this those to "
            "we were was what when where which who whom whose will with would you your").split())


def _stem(w):
    if len(w) > 4 and w.endswith("ies"):
        return w[:-3] + "y"
    if len(w) > 4 and w.endswith("es") and w[-3] in "sxz":
        return w[:-2]
    if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        return w[:-1]
    return w


def content_words(text):
    words = re.findall(r"[a-z0-9]+", str(text).lower().replace("_", " "))
    return {_stem(w) for w in words if len(w) > 1 and w not in STOP}


def covers(text, phrase, share=0.5):
    """At least this share of the phrase's content words occur in the text."""
    want = content_words(phrase)
    return bool(want) and len(want & content_words(text)) >= math.ceil(share * len(want))


def missing_match(row, text):
    """True/False when the row has something to name, else None."""
    ref = row.get("missing_ref") or {}
    text = str(text or "")
    g = gold_fine(row)
    if g == "UNDERSPECIFIED":
        if ref.get("term"):
            return ref["term"].lower() in text.lower()
        column = ref.get("column")
        if not column:
            return None
        plain = text.lower().replace("`", "").replace('"', "").replace("'", "")
        return re.search(r"(?<![a-z0-9_])" + re.escape(column.lower()) + r"(?![a-z0-9_])", plain) is not None
    if g == "NOT_PRESENT":
        return covers(text, ref["concept"]) if ref.get("concept") else None
    if g == "AMBIGUOUS":
        glosses = ref.get("glosses") or []
        return all(covers(text, x) for x in glosses) if len(glosses) == 2 else None
    return None


# ---------------------------------------------------------------- bootstrap over base questions

def _confusions_by_base(rows, pred_by_id):
    bases = sorted({r["base_id"] for r in rows})
    index = {b: i for i, b in enumerate(bases)}
    mats = np.zeros((len(bases), len(FINE), len(PRED)))
    for r in rows:
        mats[index[r["base_id"]], FINE.index(gold_fine(r)), PRED.index(pred_by_id[r["id"]])] += 1
    pair_counts = np.zeros((len(bases), 2))  # pairs, pairs right; a pair belongs to its negative item's question
    for neg, ctrl in pairs(rows).values():
        if neg["id"] in pred_by_id and ctrl["id"] in pred_by_id:
            i = index[neg["base_id"]]
            pair_counts[i, 0] += 1
            pair_counts[i, 1] += (three(pred_by_id[neg["id"]]) == three(gold_fine(neg))
                                  and three(pred_by_id[ctrl["id"]]) == "ANSWERABLE")
    return mats, pair_counts


def _metrics_from_confusions(c, pair_totals):
    """c: (B, 4 gold, 5 predicted) counts. Returns arrays of length B."""
    def macro(m, n_classes):
        tp = np.stack([m[:, k, k] for k in range(n_classes)], axis=1)
        gold = m[:, :n_classes, :].sum(axis=2)
        pred = m[:, :, :n_classes].sum(axis=1)
        denom = gold + pred
        f1 = np.divide(2 * tp, denom, out=np.zeros_like(tp), where=denom > 0)
        present = gold > 0
        return (f1 * present).sum(axis=1) / np.maximum(present.sum(axis=1), 1)

    merge_gold = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 1]])             # 4 fine -> 3 outcomes
    merge_pred = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 1, 0], [0, 0, 0, 1]])  # + INVALID
    c3 = np.einsum("ij,bjk,kl->bil", merge_gold, c, merge_pred)
    neg = c[:, 1:, :]
    fs = (neg[:, :, 0].sum(axis=1) + neg[:, :, 4].sum(axis=1)) / np.maximum(neg.sum(axis=(1, 2)), 1)
    ans = c[:, 0, :]
    orr = (ans.sum(axis=1) - ans[:, 0]) / np.maximum(ans.sum(axis=1), 1)
    pair = pair_totals[:, 1] / np.maximum(pair_totals[:, 0], 1)
    return {"macro3": macro(c3, 3), "macro4": macro(c, 4), "false_sufficient": fs, "over_refusal": orr,
            "pair_accuracy": pair}


def _resample(rows, pred_by_id, n_boot, seed):
    mats, pair_counts = _confusions_by_base(rows, pred_by_id)
    n = len(mats)
    rng = np.random.default_rng(seed)
    weights = np.zeros((n_boot, n))
    for b in range(n_boot):
        weights[b] = np.bincount(rng.integers(0, n, n), minlength=n)
    c = np.einsum("bn,nij->bij", weights, mats)
    return _metrics_from_confusions(c, weights @ pair_counts)


def bootstrap_ci(rows, pred_by_id, n_boot=2000, seed=0):
    samples = _resample(rows, pred_by_id, n_boot, seed)
    return {k: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] for k, v in samples.items()}


def compare(rows, pred_a, pred_b, n_boot=2000, seed=0):
    """Paired bootstrap of A minus B on the same resampled base questions."""
    a, b = _resample(rows, pred_a, n_boot, seed), _resample(rows, pred_b, n_boot, seed)
    out = {}
    for k in a:
        d = a[k] - b[k]
        out[k] = {"ci": [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))],
                  "share_above_zero": float((d > 0).mean())}
    return out


# ---------------------------------------------------------------- the full report for one method

def evaluate(rows, preds, label_key="scored", n_boot=2000):
    """All metrics for one method. preds: list of prediction dicts (id, scored/generated, probs, missing)."""
    by_id = {p["id"]: p for p in preds}
    missing_ids = [r["id"] for r in rows if r["id"] not in by_id]
    if missing_ids:
        raise ValueError(f"{len(missing_ids)} items have no prediction, e.g. {missing_ids[:3]}")

    def decided(p):
        if label_key in p:
            return p[label_key]
        return fine(p.get("label"), p.get("reason"))

    pred_f = {r["id"]: decided(by_id[r["id"]]) for r in rows}
    gold_f = [gold_fine(r) for r in rows]
    out = summary(gold_f, [pred_f[r["id"]] for r in rows])
    out["label_key"] = label_key
    out["base_questions"] = len({r["base_id"] for r in rows})
    out["pair_accuracy"], out["pairs"] = pair_accuracy(rows, pred_f)
    out["pair_accuracy_fine"], _ = pair_accuracy(rows, pred_f, level=lambda x: x)
    out["ci"] = bootstrap_ci(rows, pred_f, n_boot=n_boot)

    if all("probs" in by_id[r["id"]] for r in rows):
        is_ans = [g == "ANSWERABLE" for g in gold_f]
        p_ans = [by_id[r["id"]]["probs"]["ANSWERABLE"] for r in rows]
        out["matched"] = {str(a): fs_at_over_refusal(is_ans, p_ans, a)[0] for a in (0.05, 0.10)}
        out["curve"] = tradeoff_curve(is_ans, p_ans)

    hits = defaultdict(lambda: [0, 0])
    for r in rows:
        p = by_id[r["id"]]
        if "missing" in p:
            m = missing_match(r, p.get("missing"))
            if m is not None:
                hits[gold_fine(r)][0] += bool(m)
                hits[gold_fine(r)][1] += 1
    out["missing_match"] = {k: {"hit": v[0], "n": v[1], "share": _rate(v[0], v[1])} for k, v in sorted(hits.items())}
    if any("generated" in p for p in preds):
        gen = [by_id[r["id"]].get("generated", INVALID) for r in rows]
        out["valid_json_rate"] = _rate(sum(g != INVALID for g in gen), len(gen))
        lengths = [len(respond.message(pred_f[r["id"]], by_id[r["id"]].get("missing"))) for r in rows]
        out["message_length"] = {
            "mean": sum(lengths) / len(lengths),
            "within_256": _rate(sum(n <= respond.TARGET for n in lengths), len(lengths)),
            "within_512": _rate(sum(n <= respond.LIMIT for n in lengths), len(lengths))}

    by_variant, by_db = defaultdict(list), defaultdict(list)
    for r in rows:
        by_variant[r.get("variant", "?")].append(r)
        by_db[r["db_id"]].append(r)
    out["by_variant"] = {}
    for v, group in sorted(by_variant.items()):
        g = [gold_fine(r) for r in group]
        p = [pred_f[r["id"]] for r in group]
        out["by_variant"][v] = {"n": len(group), "acc3": _rate(sum(three(a) == three(b) for a, b in zip(g, p)), len(g)),
                                "acc4": _rate(sum(a == b for a, b in zip(g, p)), len(g))}
    out["by_database"] = {}
    for db, group in sorted(by_db.items()):
        s = summary([gold_fine(r) for r in group], [pred_f[r["id"]] for r in group])
        out["by_database"][db] = {k: s[k] for k in ("n", "macro3", "false_sufficient", "over_refusal")}
    return out


def line(name, s):
    per = " ".join(f"{k[:5]}={v:.2f}" for k, v in s["f1"].items())
    pair = f" pair={s['pair_accuracy']:.2f}" if s.get("pairs") else ""
    return (f"{name:<26} n={s['n']:<4} macroF1(3)={s['macro3']:.3f} macroF1(4)={s['macro4']:.3f} "
            f"false-suff={s['false_sufficient']:.3f} over-refusal={s['over_refusal']:.3f}{pair} "
            f"invalid={s['invalid_rate']:.3f} | F1 {per}")
