"""Exploratory data analysis: the eight questions of the course guide "EDA for synthetic datasets" (build plan Step 9).

Usage (from the repository root):  python Code/evaluation/eda.py
Reads the built data and the specs, and (when they exist) the necessity check, the probe gate, model results and human
labels. Writes figures to Visuals/result_figures/eda_*.png, every number to Results/eda.json, one finding per question
to Results/eda_notes.md, and 30 random items to read by hand to Results/eda_30_items.md. What the hand reading found is
kept in Results/eda_hand_read.json ({"read": 30, "problems": [{"id", "problem"}]}) and quoted in the notes.
"""
import collections
import random
import re
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "data"))
sys.path.insert(0, str(HERE.parent / "utils"))
import check_dataset  # noqa: E402
import common  # noqa: E402
import metrics  # noqa: E402
import plot_style  # noqa: E402
import spec_lib  # noqa: E402

plt = plot_style.setup()
RESULTS = common.ROOT / "Results"
SPLITS = ["train", "val", "test"]
AUTHORS = {"opus": plot_style.SERIES[0], "sonnet": plot_style.SERIES[1], "haiku": plot_style.SERIES[2]}


def words(text):
    return re.findall(r"[a-z0-9']+", text.lower())


def plural(n, noun):
    return f"{n} {noun}" if n == 1 else f"{n} {noun}s"


def mean(values):
    values = list(values)
    return sum(values) / len(values) if values else float("nan")


def optional_json(path):
    return common.read_json(path) if Path(path).exists() else None


def base_questions(rows):
    """One row per base question (its text is the same in every variant, except partner items)."""
    out = {}
    for r in rows:
        if not r["variant"].startswith("pair_"):
            out.setdefault(r["base_id"], r)
    return list(out.values())


def shingles(text, n=3):
    w = words(text)
    return {tuple(w[i:i + n]) for i in range(max(1, len(w) - n + 1))}


def near_duplicates(questions, threshold=0.5):
    """Pairs of base questions whose word 3-grams overlap (Jaccard) at least this much."""
    sets = [shingles(q["question"]) for q in questions]
    found = []
    for i in range(len(questions)):
        for j in range(i + 1, len(questions)):
            inter = len(sets[i] & sets[j])
            if inter and inter / len(sets[i] | sets[j]) >= threshold:
                found.append((questions[i], questions[j]))
    return found


def auc(scores, positive):
    """Probability that a positive item scores above a negative one (ties count half)."""
    order = sorted(range(len(scores)), key=lambda i: scores[i])
    ranks = [0.0] * len(scores)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and scores[order[j + 1]] == scores[order[i]]:
            j += 1
        for k in range(i, j + 1):
            ranks[order[k]] = (i + j) / 2 + 1
        i = j + 1
    n_pos = sum(positive)
    n_neg = len(positive) - n_pos
    if not n_pos or not n_neg:
        return float("nan")
    return (sum(r for r, p in zip(ranks, positive) if p) - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg)


def context_features(row, spec):
    """Cues a lazy model could use without reading the question."""
    descriptions = {t["name"]: t["description"] for t in spec["tables"]}
    blank = shown = 0
    note = 0
    for line in row["context"].splitlines():
        if line.startswith("Table "):
            name, text = line[6:].split(":", 1)
            note |= text.strip() != descriptions.get(name, "").strip()
        elif line.startswith("  - ") and re.match(r"  - \w+ [A-Z]+", line):
            shown += 1
            blank += ": " not in line
    return {"context length": len(row["context"]), "question length": len(row["question"]),
            "columns shown": shown, "columns without a doc": blank, "has a note": int(note)}


# ---------------------------------------------------------------- the eight questions

def sanity(rows, specs):
    fields = ["id", "db_id", "base_id", "variant", "question", "context", "label"]
    missing = sum(1 for r in rows for f in fields if not r.get(f))
    duplicates = len(rows) - len({(r["question"], r["context"]) for r in rows})
    invalid = sum(metrics.gold_fine(r) == metrics.INVALID for r in rows)
    checker = check_dataset.Checker(specs)
    checker.check(rows)
    failed = len({f.split(": ", 1)[0] for f in checker.failures})
    rng = random.Random(30)
    by_variant = collections.defaultdict(list)
    for r in rows:
        by_variant[r["variant"]].append(r)
    sample, variants = [], sorted(by_variant)
    while len(sample) < 30 and any(by_variant.values()):
        for v in variants:
            if by_variant[v] and len(sample) < 30:
                sample.append(by_variant[v].pop(rng.randrange(len(by_variant[v]))))
    blocks = [f"## {k}. `{r['id']}` ({r['variant']}, {r['reason'] or r['label']})\n\n**Question:** {r['question']}\n\n"
              f"**Missing:** {r['missing_text'] or '-'}\n\n```\n{r['context']}\n```\n"
              for k, r in enumerate(sample, 1)]
    (RESULTS / "eda_30_items.md").write_text(
        "# 30 random items, one or more per variant, to read by hand\n\n" + "\n".join(blocks),
        encoding="utf-8", newline="\n")
    hand = optional_json(RESULTS / "eda_hand_read.json")
    return {"items": len(rows), "missing_fields": missing, "duplicates": duplicates, "invalid_labels": invalid,
            "execution_check_failures": len(checker.failures), "items_failing": failed, "hand_read": hand}


def coverage(rows):
    variants = sorted({r["variant"] for r in rows})
    order = [g for groups in common.read_json(common.CONFIGS / "splits.json").values() for g in groups]
    groups = sorted({r["domain_group"] for r in rows}, key=lambda g: (order.index(g) if g in order else 99, g))
    table = collections.Counter((r["variant"], r["domain_group"]) for r in rows)
    empty = [f"{v} x {g}" for v in variants for g in groups if not table[(v, g)]]
    roles = collections.Counter((r["variant"], (r.get("removed") or {}).get("role")) for r in rows
                                if (r.get("removed") or {}).get("role"))
    fig, ax = plt.subplots(figsize=(9, 5))
    data = [[table[(v, g)] for g in groups] for v in variants]
    from matplotlib.colors import LinearSegmentedColormap
    ax.imshow(data, cmap=LinearSegmentedColormap.from_list("blues", plot_style.BLUES), aspect="auto")
    top = max(max(row) for row in data) or 1
    for i, row in enumerate(data):
        for j, value in enumerate(row):
            ax.text(j, i, value, ha="center", va="center", fontsize=8,
                    color="#ffffff" if value > 0.6 * top else plot_style.INK)
    ax.set_xticks(range(len(groups)), [g.replace("_", "\n") for g in groups], fontsize=8)
    ax.set_yticks(range(len(variants)), variants)
    ax.grid(False)
    ax.set_title("Items per variant and domain group")
    plot_style.save(fig, "eda_2_coverage")
    return {"variants": variants, "domain_groups": groups, "empty_cells": empty,
            "removed_column_role": {f"{v} / {role}": n for (v, role), n in sorted(roles.items())}}


def spec_stats(spec, questions):
    docs = [len(words(c.get("doc", ""))) for t in spec["tables"] for c in t["columns"] if c.get("doc")]
    return {"tables": len(spec["tables"]), "columns_per_table": mean(len(t["columns"]) for t in spec["tables"]),
            "doc_words": mean(docs), "question_words": mean(len(words(q)) for q in questions)}


def realism(specs, rows, real_rows):
    synthetic = [spec_stats(s, [q["question"] for q in base_questions([r for r in rows if r["db_id"] == db])])
                 for db, s in specs.items()]
    real_spec_path = common.ROOT / "Data" / "real" / "student_club.json"
    real = None
    if real_spec_path.exists() and real_rows:
        real = spec_stats(spec_lib.load_spec(real_spec_path), [q["question"] for q in base_questions(real_rows)])
    titles = {"tables": "Tables per database", "columns_per_table": "Columns per table",
              "doc_words": "Words per column description", "question_words": "Words per question"}
    fig, axes = plt.subplots(1, 4, figsize=(11, 3))
    for ax, (key, title) in zip(axes, titles.items()):
        values = [s[key] for s in synthetic]
        ax.boxplot(values, positions=[0], widths=0.5, showfliers=True,
                   medianprops={"color": plot_style.SERIES[0], "linewidth": 2},
                   boxprops={"color": plot_style.SERIES[0]}, whiskerprops={"color": plot_style.AXIS},
                   capprops={"color": plot_style.AXIS}, flierprops={"markeredgecolor": plot_style.SERIES[0]})
        if real:
            ax.plot([1], [real[key]], "o", color=plot_style.SERIES[1], markersize=9)
        ax.set_xticks([0, 1], ["synthetic", "student_club"])
        ax.set_xlim(-0.6, 1.5)
        ax.set_ylim(0, 1.12 * max(values + ([real[key]] if real else [])))  # headroom for the top markers
        ax.set_title(title, fontsize=10)
    plot_style.save(fig, "eda_3_realism")
    return {"synthetic_mean": {k: mean(s[k] for s in synthetic) for k in titles}, "real": real,
            "databases": len(synthetic)}


def variability(rows):
    questions = base_questions(rows)
    pairs = near_duplicates(questions)
    authors = [a for a in AUTHORS if any(q["author_model"] == a for q in questions)]
    first = collections.defaultdict(collections.Counter)
    vocabulary = collections.defaultdict(set)
    for q in questions:
        w = words(q["question"])
        first[q["author_model"]][w[0]] += 1
        vocabulary[q["author_model"]].update(w)
    top = [w for w, _ in collections.Counter(words(q["question"])[0] for q in questions).most_common(8)]
    fig, ax = plt.subplots(figsize=(9, 3.2))
    width = 0.8 / max(1, len(authors))
    for k, author in enumerate(authors):
        total = sum(first[author].values())
        ax.bar([i + k * width for i in range(len(top))], [first[author][w] / total for w in top], width=width * 0.9,
               color=AUTHORS[author], label=author)
    ax.set_xticks([i + width * (len(authors) - 1) / 2 for i in range(len(top))], top)
    ax.yaxis.set_major_formatter(plt.matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    ax.set_title("First word of the question, by author model")
    ax.legend()
    ax.grid(axis="x", visible=False)
    plot_style.save(fig, "eda_4_variability")
    commonest = collections.Counter(words(q["question"])[0] for q in questions).most_common(1)[0]
    return {"base_questions": len(questions), "distinct_texts": len({q["question"] for q in questions}),
            "near_duplicate_pairs": len(pairs),
            "near_duplicate_examples": [[a["question"], b["question"]] for a, b in pairs[:5]],
            "commonest_first_word": {"word": commonest[0], "share": commonest[1] / len(questions)},
            "vocabulary_by_author": {a: len(vocabulary[a]) for a in authors},
            "questions_by_author": {a: sum(first[a].values()) for a in authors}}


def label_quality(rows, sanity_result):
    necessity = optional_json(common.ROOT / "Data" / "processed" / "necessity_drops.json")
    out = {"execution_pass_share": 1 - sanity_result["items_failing"] / max(1, len(rows))}
    if necessity:
        checked = sum(necessity["checked_by_variant"].values())
        dropped = sum(necessity["dropped_by_variant"].values())
        out["necessity"] = {"checked": checked, "dropped": dropped, "dropped_share": dropped / max(1, checked),
                            "by_variant": {v: {"checked": n, "dropped": necessity["dropped_by_variant"].get(v, 0)}
                                           for v, n in sorted(necessity["checked_by_variant"].items())},
                            "splits": necessity["splits"]}
    agreement = optional_json(RESULTS / "metrics" / "agreement_audit60.json")
    if agreement:
        out["human"] = {k: agreement[k] for k in ("labelled", "between_raters", "against_construction")
                        if k in agreement}
    return out


def leakage(rows, specs):
    splits_of_db, splits_of_group = collections.defaultdict(set), collections.defaultdict(set)
    for r in rows:
        splits_of_db[r["db_id"]].add(r["split"])
        splits_of_group[r["domain_group"]].add(r["split"])
    questions = base_questions(rows)
    text_splits = collections.defaultdict(set)
    for q in questions:
        text_splits[q["question"].lower()].add(q["split"])
    across = [p for p in near_duplicates(questions) if p[0]["split"] != p[1]["split"]]
    features = [context_features(r, specs[r["db_id"]]) for r in rows]
    answerable = [r["label"] == "ANSWERABLE" for r in rows]
    cues = {name: auc([f[name] for f in features], answerable) for name in features[0]}
    fine = [metrics.gold_fine(r) for r in rows]
    by_label = {lab: {name: mean(f[name] for f, g in zip(features, fine) if g == lab) for name in features[0]}
                for lab in metrics.FINE}
    mix = check_dataset.label_mix(rows)
    one_label = sum(n for k, n in mix.items() if "+" not in k)
    probes = {}
    for name in ("b0-majority", "b1-question", "b1-context", "b1-length"):
        result = optional_json(RESULTS / "metrics" / f"{name}.val.json")
        if result:
            probes[name] = {"macro3": result["macro3"], "f1_ambiguous": result["f1"]["AMBIGUOUS"]}
    fig, ax = plt.subplots(figsize=(7, 2.8))
    names = list(cues)
    ax.barh(range(len(names)), [cues[n] - 0.5 for n in names], left=0.5, height=0.55, color=plot_style.SERIES[0])
    for i, n in enumerate(names):
        ax.text(max(cues[n], 0.5) + 0.01, i, f"{cues[n]:.2f}", va="center", fontsize=9)
    ax.set_yticks(range(len(names)), names)
    ax.invert_yaxis()
    ax.set_xlim(0.2, 0.8)
    ax.axvline(0.5, color=plot_style.AXIS, linewidth=1)
    ax.set_title("Can one surface feature tell ANSWERABLE from the rest? (AUC; 0.5 = no)")
    ax.grid(axis="y", visible=False)
    plot_style.save(fig, "eda_6_leakage")
    return {"databases_in_two_splits": sum(len(v) > 1 for v in splits_of_db.values()),
            "groups_in_two_splits": sum(len(v) > 1 for v in splits_of_group.values()),
            "question_texts_in_two_splits": sum(len(v) > 1 for v in text_splits.values()),
            "near_duplicates_across_splits": len(across), "feature_auc": cues, "feature_means_by_label": by_label,
            "base_questions_with_one_label": one_label, "base_questions": sum(mix.values()), "probes_val": probes,
            "gate_g1": optional_json(RESULTS / "metrics" / "gate_g1.json"),
            "probe_chance": optional_json(RESULTS / "metrics" / "probe_chance.json")}


def balance(rows):
    def shares(key):
        out = {}
        for value in sorted({r[key] for r in rows}):
            part = [metrics.gold_fine(r) for r in rows if r[key] == value]
            out[value] = {lab: part.count(lab) / len(part) for lab in metrics.FINE}
        return out

    by_split, by_group, by_author = shares("split"), shares("domain_group"), shares("author_model")
    panels = [("Split", [s for s in SPLITS if s in by_split], by_split),
              ("Domain group", sorted(by_group), by_group),
              ("Author model", [a for a in AUTHORS if a in by_author], by_author)]
    fig, axes = plt.subplots(3, 1, figsize=(8, 7), gridspec_kw={"height_ratios": [len(p[1]) for p in panels]})
    for ax, (title, groups, data) in zip(axes, panels):
        plot_style.stacked_shares(ax, groups, data, metrics.FINE, plot_style.LABELS)
        ax.set_title(f"Label shares by {title.lower()}")
    from matplotlib.patches import Patch
    axes[0].legend(handles=[Patch(color=plot_style.LABELS[k], label=k) for k in metrics.FINE],
                   ncols=4, loc="lower left", bbox_to_anchor=(0, 1.25), fontsize=9)
    fig.tight_layout()
    plot_style.save(fig, "eda_7_balance")
    return {"by_split": by_split, "by_domain_group": by_group, "by_author_model": by_author,
            "counts": {s: dict(collections.Counter(metrics.gold_fine(r) for r in rows if r["split"] == s))
                       for s in by_split}}


def difficulty():
    found = {}
    for name, set_name in [("b2-zero-qwen15", "subset150"), ("b3-fewshot-qwen15", "subset150"),
                           ("t1-seed1", "subset150"), ("b4-claude-sonnet", "subset150")]:
        result = optional_json(RESULTS / "metrics" / f"{name}.{set_name}.json")
        if result:
            found[name] = {"acc3": result["acc3"], "macro3": result["macro3"],
                           "by_variant_acc3": {v: d["acc3"] for v, d in result["by_variant"].items()}}
    if not found:
        return {"available": False}
    rows, source = common.load_set("subset150")
    preds = {}
    for name in found:
        path = RESULTS / "predictions" / f"{name}.{'subset150' if name.startswith('b4') else source}.jsonl"
        key = "generated" if name.startswith("b4") else "scored"
        preds[name] = {p["id"]: p[key] for p in common.load_jsonl(path)}
    wrong_everywhere = [r for r in rows if all(metrics.three(preds[n].get(r["id"], metrics.INVALID))
                                               != metrics.three(metrics.gold_fine(r)) for n in preds)]
    return {"available": True, "methods": found, "items": len(rows), "wrong_for_every_method": len(wrong_everywhere),
            "hardest_examples": [{"id": r["id"], "variant": r["variant"], "question": r["question"]}
                                 for r in wrong_everywhere[:8]]}


# ---------------------------------------------------------------- notes

def notes(e):
    s, c, re_, v, q, l, b, d = (e[k] for k in ("sanity", "coverage", "realism", "variability", "label_quality",
                                               "leakage", "balance", "difficulty"))
    pct = lambda x: f"{x:.0%}"  # noqa: E731
    out = []
    problems = (s["hand_read"] or {}).get("problems")
    hand = (f" Reading {s['hand_read']['read']} random items found {s['hand_read']['wrong_labels']} wrong labels and "
            f"{len(problems)} borderline cases (read by {s['hand_read']['reader']})."
            if s["hand_read"] else " The 30-item hand reading is still to do.")
    ok = not (s["missing_fields"] or s["duplicates"] or s["invalid_labels"] or s["execution_check_failures"])
    out.append(("Sanity: is the data correct?",
                f"{s['items']} items have {s['missing_fields']} missing fields, {s['duplicates']} duplicate "
                f"(question, context) pairs, {s['invalid_labels']} invalid labels and {s['items_failing']} items that "
                f"fail an execution check.{hand} " + ("Nothing to change in the builder." if ok else
                                                      "The builder must be fixed before any model run.")))
    out.append(("Coverage: is everything included?",
                f"{len(c['variants'])} variants across {len(c['domain_groups'])} domain groups leave "
                f"{len(c['empty_cells'])} empty cells" + (f" ({', '.join(c['empty_cells'][:6])})" if c["empty_cells"]
                                                          else "") +
                ". Removals hit both WHERE and SELECT roles, so the results can be split by role in the error "
                "analysis."))
    syn, real = re_["synthetic_mean"], re_["real"]
    if real:
        out.append(("Realism: does it look like real data?",
                    f"Synthetic databases have {syn['tables']:.1f} tables of {syn['columns_per_table']:.1f} columns, "
                    f"descriptions of {syn['doc_words']:.1f} words and questions of {syn['question_words']:.1f} words; "
                    f"the real student_club database has {real['tables']} tables of {real['columns_per_table']:.1f} "
                    f"columns, {real['doc_words']:.1f}-word descriptions and {real['question_words']:.1f}-word "
                    "questions. The gap is why the real set is reported separately."))
    out.append(("Variability: is it repetitive?",
                f"{v['base_questions']} base questions have {v['distinct_texts']} distinct texts and "
                f"{plural(v['near_duplicate_pairs'], 'near-duplicate pair')}; the commonest first word "
                f"(\"{v['commonest_first_word']['word']}\") opens {pct(v['commonest_first_word']['share'])} of them. "
                "Splits are by database, so a repeated phrasing cannot carry an answer across splits."))
    nec = q.get("necessity")
    human = q.get("human", {}).get("between_raters")
    out.append(("Label quality: can the labels be trusted?",
                f"{pct(q['execution_pass_share'])} of items pass the execution checks. " +
                (f"The solver check read {nec['checked']} negative items of {nec['splits'].replace(',', ' and ')} and removed "
                 f"{nec['dropped']} ({pct(nec['dropped_share'])}) that could be answered another way. " if nec else
                 "The solver check has not run yet. ") +
                (f"Two human raters agree with kappa {human['kappa3']:.2f} on three outcomes." if human else
                 "Human agreement is added when the labels arrive.")))
    worst = max(l["feature_auc"], key=lambda k: abs(l["feature_auc"][k] - 0.5))
    probe_text = ""
    if "b1-question" in l["probes_val"] and "b0-majority" in l["probes_val"]:
        p = l["probes_val"]
        probe_text = (f" On validation the question-only probe reaches macro-F1 {p['b1-question']['macro3']:.3f} and "
                      f"the context-only probe {p['b1-context']['macro3']:.3f}, against "
                      f"{p['b0-majority']['macro3']:.3f} for the majority label.")
    chance = (l.get("probe_chance") or {}).get("sets", {}).get("val")
    if chance:
        q_probe, c_probe = chance["probes"]["b1-question"], chance["probes"]["b1-context"]
        probe_text += (" Macro-F1 pays for any answer in a rare class: guessing in the right proportions already "
                       "scores 0.333. Against its own answers shuffled across items, the question-only probe gains "
                       f"{100 * (q_probe['macro3'] - q_probe['shuffled']['mean']):.1f} points "
                       f"(p = {q_probe['shuffled']['p_value']}) and the context-only probe "
                       f"{100 * (c_probe['macro3'] - c_probe['shuffled']['mean']):.1f} "
                       f"(p = {c_probe['shuffled']['p_value']}).")
    gate = l.get("gate_g1")
    out.append(("Leakage: can the model cheat?",
                f"{l['databases_in_two_splits']} databases and {l['groups_in_two_splits']} domain groups appear in two "
                f"splits, {l['question_texts_in_two_splits']} question texts repeat across splits, and the strongest "
                f"surface feature ({worst}) separates ANSWERABLE with AUC {l['feature_auc'][worst]:.2f}." + probe_text +
                (" Gate G1 passed." if gate and gate["pass"] else " Gate G1 failed: see gate_g1.json." if gate else "")))
    spread = max(abs(b["by_author_model"][a]["ANSWERABLE"] - b["by_split"]["train"]["ANSWERABLE"])
                 for a in b["by_author_model"])
    out.append(("Bias and balance",
                "ANSWERABLE is " + ", ".join(f"{pct(b['by_split'][s]['ANSWERABLE'])} of {s}"
                                             for s in SPLITS if s in b["by_split"]) +
                f"; across author models the ANSWERABLE share differs from train by at most "
                f"{plural(round(100 * spread), 'point')}. "
                "Metrics are macro-averaged, so the class sizes do not set the headline."))
    if d["available"]:
        text = ", ".join(f"{n} {pct(m['acc3'])}" for n, m in d["methods"].items())
        out.append(("Difficulty: does it separate weak from strong?",
                    f"Three-outcome accuracy on the {d['items']}-item subset: {text}; "
                    f"{d['wrong_for_every_method']} items are wrong for every method."))
    else:
        out.append(("Difficulty: does it separate weak from strong?",
                    "Added after the baselines and the Claude reference have run (Steps 10 and 12)."))
    lines = ["# EDA findings", "", "Written by `Code/evaluation/eda.py`; every number is in `Results/eda.json`.", ""]
    for k, (title, text) in enumerate(out, 1):
        lines += [f"**{k}. {title}** {text}", ""]
    return "\n".join(lines)


def main():
    rows = common.load_jsonl(common.DATA)
    specs = {p.stem: spec_lib.load_spec(p) for p in sorted((common.ROOT / "Data" / "raw" / "specs").glob("*.json"))}
    specs = {db: s for db, s in specs.items() if any(r["db_id"] == db for r in rows)}
    real_rows = common.load_jsonl(common.REAL) if common.REAL.exists() else []
    result = {"data_sha256": common.sha256_file(common.DATA), "commit": common.git_commit()}
    result["sanity"] = sanity(rows, specs)
    result["coverage"] = coverage(rows)
    result["realism"] = realism(specs, rows, real_rows)
    result["variability"] = variability(rows)
    result["label_quality"] = label_quality(rows, result["sanity"])
    result["leakage"] = leakage(rows, specs)
    result["balance"] = balance(rows)
    result["difficulty"] = difficulty()
    common.write_json(RESULTS / "eda.json", result)
    (RESULTS / "eda_notes.md").write_text(notes(result), encoding="utf-8", newline="\n")
    print(notes(result))


if __name__ == "__main__":
    main()
