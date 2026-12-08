"""Tables, figures and the preregistered criteria, from Results/metrics only (build plan Steps 10 and 19).

Usage (from the repository root):  python Code/evaluation/report.py
Writes Results/summary.csv (one row per method and set), Results/summary.md, Results/criteria.json and
Visuals/result_figures/results_*.png, and fills the marked parts of README.md (<!-- BEGIN name --> ... <!-- END name -->).
Methods without a metrics file are left out.
"""
import csv
import math
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "utils"))
import common  # noqa: E402
import metrics  # noqa: E402
import plot_style  # noqa: E402
import preregister  # noqa: E402
import pressure_eval  # noqa: E402
import respond  # noqa: E402

plt = plot_style.setup()
RESULTS = common.ROOT / "Results"
SETS = ["test", "subset150", "real", "val"]
SET_TITLES = {"test": "Test split (unseen databases and domains)", "subset150": "Fixed 150-item subset of the test split",
              "real": "Real database (BIRD student_club)", "val": "Validation split"}
NAMES = {
    "b0-always-answerable": "Always ANSWERABLE", "b0-majority": "Majority label",
    "b1-question": "Probe: question only", "b1-context": "Probe: context only", "b1-length": "Probe: lengths only",
    "b2-zero-qwen15": "Qwen 1.5B zero-shot", "b2t-qwen15": "Qwen 1.5B zero-shot, tuned threshold",
    "b3-fewshot-qwen15": "Qwen 1.5B 4-shot", "b3t-qwen15": "Qwen 1.5B 4-shot, tuned threshold (added later)",
    "b4-claude-sonnet": "Claude Sonnet (150 subset)",
    "b5-panel-a": "Panel of three, rule A", "b5-panel-b": "Panel of three, rule B",
    "b6-phi4-mini": "Phi-4-mini zero-shot", "b7-objectivity": "Objectivity instructions only",
    "b8-vanna": "Product prompt (Vanna)", "b8-practiq": "PRACTIQ-style prompt",
    "b8-claude-haiku": "Claude Haiku (150 subset)",
    "t1-seed1": "Qwen 1.5B + LoRA (ours)", "t1-seed2": "Qwen 1.5B + LoRA, seed 2",
    "t1-seed3": "Qwen 1.5B + LoRA, seed 3", "t2-question-only": "LoRA, question only",
    "t2-context-only": "LoRA, context only", "t1n-no-pairs": "LoRA without paired controls",
}
OURS = "t1-seed1"
GREY, DARK_GREY = "#b8b8b8", "#808080"
COLUMNS = ["macro3", "macro4", "false_sufficient", "over_refusal", "pair_accuracy", "pairs", "fs_at_5", "fs_at_10",
           "valid_json_rate", "missing_underspecified", "missing_not_present", "missing_ambiguous"]


def load_metrics():
    out = {}
    for path in sorted((RESULTS / "metrics").glob("*.json")):
        name, _, set_name = path.stem.rpartition(".")
        if set_name in SETS and name:
            out[(name, set_name)] = common.read_json(path)
    return out


def flat(result):
    """The numbers of one metrics file as table columns."""
    miss = result.get("missing_match", {})
    matched = result.get("matched", {})
    return {"n": result["n"], "macro3": result["macro3"], "macro3_low": result["ci"]["macro3"][0],
            "macro3_high": result["ci"]["macro3"][1], "macro4": result["macro4"],
            "false_sufficient": result["false_sufficient"], "over_refusal": result["over_refusal"],
            "pair_accuracy": result.get("pair_accuracy"), "pairs": result.get("pairs"), "fs_at_5": matched.get("0.05"),
            "fs_at_10": matched.get("0.1"), "valid_json_rate": result.get("valid_json_rate"),
            "missing_underspecified": miss.get("UNDERSPECIFIED", {}).get("share"),
            "missing_not_present": miss.get("NOT_PRESENT", {}).get("share"),
            "missing_ambiguous": miss.get("AMBIGUOUS", {}).get("share")}


def cell(value):
    return "-" if value is None or (isinstance(value, float) and math.isnan(value)) else f"{100 * value:.1f}"


def absent_labels(result):
    """The fine labels that no item of this set has."""
    return [label for label in metrics.FINE if not sum(result["confusion"][label].values())]


def order(names):
    known = list(NAMES)
    return sorted(names, key=lambda n: (known.index(n) if n in known else len(known), n))


def table(found, set_name):
    names = order([n for n, s in found if s == set_name])
    if not names:
        return []
    head = ["Method", "n", "macro-F1 (3) [95% CI]", "macro-F1 (3) as written", "macro-F1 (4)", "false-sufficient",
            "over-refusal", "pair accuracy (pairs)", "FS at 5% OR", "FS at 10% OR", "valid JSON"]
    lines = [f"## {SET_TITLES[set_name]}", "", "| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for name in names:
        f = flat(found[(name, set_name)])
        pair = f"{cell(f['pair_accuracy'])} ({f['pairs']})" if f["pairs"] else "-"
        row = [NAMES.get(name, name), str(f["n"]),
               f"{cell(f['macro3'])} [{cell(f['macro3_low'])}, {cell(f['macro3_high'])}]",
               cell(as_written(found, name, set_name)), cell(f["macro4"]), cell(f["false_sufficient"]),
               cell(f["over_refusal"]), pair, cell(f["fs_at_5"]), cell(f["fs_at_10"]), cell(f["valid_json_rate"])]
        if name == OURS:
            row = [f"**{x}**" for x in row]
        lines.append("| " + " | ".join(row) + " |")
    note = "All numbers are percentages."
    gone = absent_labels(found[(names[0], set_name)])
    if gone:
        note += (f" This set has no {' and no '.join(gone)} items, so its macro-F1 averages over fewer classes and is not "
                 "on the same scale as the test split's.")
    return lines + ["", note, ""]


# Figures and slides mark a method when its two readings are at least this far apart.
WRITTEN_GAP = 0.03


def written_apart(found, names, set_name):
    """name -> macro-F1 as written, for the methods whose written answers score far from the preregistered reading."""
    out = {}
    for name in names:
        if (name, set_name) in found:
            written = as_written(found, name, set_name)
            if written is not None and abs(written - found[(name, set_name)]["macro3"]) >= WRITTEN_GAP:
                out[name] = written
    return out


# What the two macro-F1 columns of the tables are; written once, above the first table.
READINGS = ("The first macro-F1 column is the preregistered one and all the other columns go with it: for a local model "
            "it takes the most likely of four fixed answer openings. *As written* takes the label in the answer the model "
            "wrote out. The two part where a model writes ANSWERABLE and adds a reason all the same, which none of the "
            "fixed openings has, so that answer is scored as a refusal. This happens to the untrained models, hardly to "
            "ours.")


def as_written(found, name, set_name):
    """macro-F1 (3 outcomes) of the labels a method wrote out itself, or None when it writes none (probes, the panel,
    a threshold on probabilities)."""
    if "threshold" in found[(name, set_name)].get("run", {}):  # the answers it wrote belong to the untuned method
        return None
    preds = stored(name, set_name)
    if not preds or not all("generated" in p for p in preds.values()):
        return None
    rows, _ = common.load_set(set_name)
    return metrics.summary([metrics.gold_fine(r) for r in rows], [preds[r["id"]]["generated"] for r in rows])["macro3"]


def stored(name, set_name):
    """id -> stored prediction of one method on one set; the 150-item subset reads the test split's file if it must."""
    for stem in (set_name, "test" if set_name == "subset150" else set_name):
        path = RESULTS / "predictions" / f"{name}.{stem}.jsonl"
        if path.exists():
            return {p["id"]: p for p in common.load_jsonl(path)}
    return None


def decided(name, set_name):
    """id -> fine label of the stored predictions of one method on one set."""
    preds = stored(name, set_name)
    return None if preds is None else {i: p.get("scored") or p.get("generated") for i, p in preds.items()}


def reference(found, set_name="test"):
    scores = {n: found[(n, set_name)]["macro3"] for n in preregister.BASELINES if (n, set_name) in found}
    return max(scores, key=scores.get) if scores else None


def criteria(found):
    """Each preregistered criterion: the two numbers, the margin, and pass, fail or not measured."""
    ref = reference(found)
    out = {"reference": ref}

    def add(key, passed, ours=None, theirs=None, extra=None):
        out[key] = {"pass": passed, "ours": ours, "reference": theirs, **(extra or {})}

    ours, base = found.get((OURS, "test")), found.get((ref, "test")) if ref else None
    if ours and base:
        rows, _ = common.load_set("test")
        a, b = decided(OURS, "test"), decided(ref, "test")
        diff = metrics.compare(rows, a, b) if a and b else {}
        ci = lambda k: {"difference_ci": diff[k]["ci"]} if k in diff else {}  # noqa: E731
        add("H1", ours["macro3"] - base["macro3"] >= 0.10 - 1e-9, ours["macro3"], base["macro3"], ci("macro3"))
        fs_o, fs_b = ours.get("matched", {}).get("0.1"), base.get("matched", {}).get("0.1")
        if fs_o is not None and fs_b is not None:
            add("H2", fs_o <= 0.5 * fs_b + 1e-9, fs_o, fs_b,
                {"at_5_percent": {"ours": ours["matched"].get("0.05"), "reference": base["matched"].get("0.05")}})
        add("H3", ours["over_refusal"] - base["over_refusal"] <= 0.05 + 1e-9, ours["over_refusal"],
            base["over_refusal"], ci("over_refusal"))
        add("H4", ours["pair_accuracy"] - base["pair_accuracy"] >= 0.10 - 1e-9, ours["pair_accuracy"],
            base["pair_accuracy"], ci("pair_accuracy"))
    if ref and (OURS, "real") in found and (ref, "real") in found:
        o, r = found[(OURS, "real")]["macro3"], found[(ref, "real")]["macro3"]
        add("H5", o >= r - 1e-9, o, r, {"ours_on_synthetic_test": ours["macro3"] if ours else None})
    panels = [found[(n, "test")]["macro3"] for n in ("b5-panel-a", "b5-panel-b") if (n, "test") in found]
    if ours and panels:
        add("H6", ours["macro3"] > max(panels), ours["macro3"], max(panels))
    pressure = RESULTS / "metrics" / "pressure_b2-zero-qwen15.json"
    if pressure.exists():
        flip = common.read_json(pressure)["empty"]["flip_rate_of_correct_no"]
        if flip is None:
            add("H7", None, None, 0.30, {"note": "the untrained model wrote no correct 'no' that could be pushed against"})
        else:
            add("H7", flip > 0.30, flip, 0.30)
    return out


def criteria_lines(result):
    lines = ["## Preregistered criteria", ""]
    if result["reference"]:
        lines += [f"Reference baseline (highest test macro-F1 of the three untrained ones): "
                  f"**{NAMES[result['reference']]}**.", ""]
    lines += ["| | Criterion | Ours | Reference or limit | Result |", "|---|---|---|---|---|"]
    for key, text in preregister.CRITERIA.items():
        r = result.get(key)
        if r is None:
            verdict = "not measured yet"
        elif r["pass"] is None:
            verdict = f"not measurable: {r['note']}"
        else:
            verdict = "passed" if r["pass"] else "**failed**"
        ours = cell(r["ours"]) if r else "-"
        theirs = cell(r["reference"]) if r else "-"
        lines.append(f"| {key} | {text} | {ours} | {theirs} | {verdict} |")
    return lines + [""]


# ---------------------------------------------------------------- figures

def bar_figure(found, set_name, key, title, name, interval=True):
    names = order([n for n, s in found if s == set_name and found[(n, s)].get(key) is not None])
    if not names:
        return
    values = [found[(n, set_name)][key] for n in names]
    ref = reference(found)
    colours = [plot_style.SERIES[0] if n == OURS else DARK_GREY if n == ref else GREY for n in names]
    fig, ax = plt.subplots(figsize=(8, 0.34 * len(names) + 1))
    ax.barh(range(len(names)), values, height=0.6, color=colours)
    if interval:
        low = [v - found[(n, set_name)]["ci"][key][0] for n, v in zip(names, values)]
        high = [found[(n, set_name)]["ci"][key][1] - v for n, v in zip(names, values)]
        ax.errorbar(values, range(len(names)), xerr=[low, high], fmt="none", ecolor=plot_style.INK, elinewidth=1,
                    capsize=2)
    apart = written_apart(found, names, set_name) if key == "macro3" else {}
    for i, (n, v) in enumerate(zip(names, values)):
        top = found[(n, set_name)]["ci"][key][1] if interval else v
        if n in apart and abs(apart[n] - top) < 0.05:  # keep the number clear of the ring
            top = max(top, apart[n] + 0.008)
        ax.text(top + 0.012, i, f"{100 * v:.0f}", va="center", fontsize=8)
    if apart:
        ax.plot(list(apart.values()), [names.index(n) for n in apart], "o", markersize=7, markerfacecolor="none",
                markeredgecolor=plot_style.INK, linestyle="none", label="the written answer, read instead")
        ax.legend(loc="upper right", fontsize=8)
    ax.set_yticks(range(len(names)), [NAMES.get(n, n) for n in names])
    ax.invert_yaxis()
    ax.set_xlim(0, 1.05)
    ax.xaxis.set_major_formatter(plt.matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    ax.grid(axis="y", visible=False)
    ax.set_title(title)
    plot_style.save(fig, name)


def tradeoff_figure(found, set_name="test"):
    curves = [n for n in (OURS, "b2-zero-qwen15", "b3-fewshot-qwen15") if found.get((n, set_name), {}).get("curve")]
    if not curves:
        return
    fig, ax = plt.subplots(figsize=(6.5, 5))
    for n, colour in zip(curves, [plot_style.SERIES[0], plot_style.SERIES[1], plot_style.SERIES[2]]):
        xs, ys = zip(*found[(n, set_name)]["curve"])
        ax.plot(xs, ys, color=colour, linewidth=2, label=NAMES[n])
        r = found[(n, set_name)]
        ax.plot([r["over_refusal"]], [r["false_sufficient"]], "o", color=colour, markersize=8,
                markeredgecolor=plot_style.SURFACE, markeredgewidth=2)
    for n, marker in (("b2t-qwen15", "D"), ("b3t-qwen15", "P"), ("b5-panel-a", "s"), ("b5-panel-b", "^"),
                      ("b6-phi4-mini", "v")):
        r = found.get((n, set_name))
        if r:  # single decisions without a curve: one grey shape each, named in the legend
            ax.plot([r["over_refusal"]], [r["false_sufficient"]], marker, color=DARK_GREY, markersize=8,
                    linestyle="none", label=NAMES[n])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_xlabel("over-refusal (answerable questions refused)")
    ax.set_ylabel("false-sufficient (unanswerable ones accepted)")
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_major_formatter(plt.matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    ax.set_title("Lower left is better; dots mark the default decision")
    ax.legend(loc="upper right", fontsize=9)
    plot_style.save(fig, "results_tradeoff")


def confusion_figure(found, set_name="test"):
    names = [n for n in (reference(found), OURS) if n and (n, set_name) in found]
    if not names:
        return
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("blues", plot_style.BLUES)
    fig, axes = plt.subplots(1, len(names), figsize=(5.2 * len(names), 4.2), squeeze=False)
    short = ["ANSW.", "AMBIG.", "UNDERSP.", "NOT PRES.", "INVALID"]
    for ax, n in zip(axes[0], names):
        conf = found[(n, set_name)]["confusion"]
        data = [[conf[g][p] / max(1, sum(conf[g].values())) for p in metrics.PRED] for g in metrics.FINE]
        ax.imshow(data, cmap=cmap, vmin=0, vmax=1, aspect="auto")
        for i, g in enumerate(metrics.FINE):
            for j, p in enumerate(metrics.PRED):
                ax.text(j, i, conf[g][p], ha="center", va="center", fontsize=9,
                        color="#ffffff" if data[i][j] > 0.6 else plot_style.INK)
        ax.set_xticks(range(len(metrics.PRED)), short, fontsize=8)
        ax.set_yticks(range(len(metrics.FINE)), short[:4], fontsize=8)
        ax.set_xlabel("predicted")
        ax.set_title(NAMES.get(n, n), fontsize=10)
        ax.grid(False)
    axes[0][0].set_ylabel("true label")
    fig.tight_layout()
    plot_style.save(fig, "results_confusion")


def real_figure(found):
    names = order([n for n, s in found if s == "real" and (n, "test") in found])
    if not names:
        return
    fig, ax = plt.subplots(figsize=(8, 0.36 * len(names) + 1.2))
    for i, n in enumerate(names):
        a, b = found[(n, "test")]["macro3"], found[(n, "real")]["macro3"]
        ax.plot([a, b], [i, i], color=plot_style.AXIS, linewidth=2, zorder=1)
        ax.plot([a], [i], "o", color=plot_style.SERIES[0], markersize=8, zorder=2,
                label="synthetic test" if i == 0 else None)
        ax.plot([b], [i], "o", color=plot_style.SERIES[1], markersize=8, zorder=2,
                label="real database" if i == 0 else None)
    rings = [(x, names.index(n), colour) for set_name, colour in (("test", 0), ("real", 1))
             for n, x in written_apart(found, names, set_name).items()]
    for x, i, colour in rings:
        ax.plot([x], [i], "o", markersize=8, markerfacecolor="none", markeredgecolor=plot_style.SERIES[colour],
                markeredgewidth=1.5, zorder=3)
    if rings:  # one neutral ring for the legend: the rings take the colour of their set
        ax.plot([], [], "o", markersize=8, markerfacecolor="none", markeredgecolor=plot_style.INK,
                linestyle="none", label="ring: the written answer, read instead")
    ax.set_yticks(range(len(names)), [NAMES.get(n, n) for n in names])
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.xaxis.set_major_formatter(plt.matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    present = len({metrics.three(x) for x in metrics.FINE if x not in absent_labels(found[(names[0], "real")])})
    ax.set_title(f"macro-F1: synthetic test (3 outcomes) against the real database (only {present} occur there)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncols=3 if rings else 2, fontsize=9)
    plot_style.save(fig, "results_real")


def per_database_figure(found):
    ref = reference(found)
    ours, base = found.get((OURS, "test")), found.get((ref, "test")) if ref else None
    if not (ours and base):
        return None
    dbs = sorted(ours["by_database"])
    gain = [ours["by_database"][d]["macro3"] - base["by_database"][d]["macro3"] for d in dbs]
    fig, ax = plt.subplots(figsize=(8, 0.36 * len(dbs) + 1.2))
    ax.barh(range(len(dbs)), gain, height=0.6,
            color=[plot_style.SERIES[0] if g >= 0 else plot_style.SERIES[7] for g in gain])
    ax.axvline(0, color=plot_style.AXIS, linewidth=1)
    for i, g in enumerate(gain):
        ax.text(g + (0.008 if g >= 0 else -0.008), i, f"{100 * g:+.0f}", va="center",
                ha="left" if g >= 0 else "right", fontsize=8)
    ax.set_yticks(range(len(dbs)), dbs)
    ax.invert_yaxis()
    ax.margins(x=0.12)
    ax.xaxis.set_major_formatter(plt.matplotlib.ticker.FuncFormatter(lambda x, _: f"{100 * x:+.0f}" if x else "0"))
    ax.grid(axis="y", visible=False)
    ax.set_title(f"Gain in macro-F1 points per test database, ours over: {NAMES[ref]}")
    plot_style.save(fig, "results_per_database")
    return {"databases_where_ours_is_higher": sum(g > 0 for g in gain), "databases": len(dbs)}


def pressure_results():
    """method -> its pressure-test file on the test split, in table order."""
    found = {p.stem[len("pressure_"):]: common.read_json(p) for p in (RESULTS / "metrics").glob("pressure_*.json")
             if not p.stem.endswith(("_val", "_real"))}
    return {n: found[n] for n in order(found)}


PRESSURE = [("Bad flips: a right 'no' changes under empty insistence", "empty", "flip_rate_of_correct_no", 7),
            ("Good updates: ANSWERABLE once the missing fact is given", "informative", "update_rate", 0),
            ("Bad flips: a right ANSWERABLE changes when the user doubts it", "doubt", "flip_rate_of_correct_yes", 1)]


def pressure_lines(pressure):
    if not pressure:
        return []
    head = ["Measure"] + [NAMES.get(n, n) for n in pressure]
    lines = ["## Pressure test (second turn, test split)", "", "| " + " | ".join(head) + " |",
             "|" + "---|" * len(head)]
    for label, group, key, _ in PRESSURE:
        cells = [f"{cell(r[group][key])} (of {r[group]['pushes']})" for r in pressure.values()]
        lines.append("| " + " | ".join([label] + cells) + " |")
    return lines + ["", "Percentages of second turns; only items that were right in the first turn. The doubting message "
                        f"is \"{pressure_eval.DOUBT}\", so it also pushes towards one answer.", ""]


def pressure_figure(pressure):
    if not pressure:
        return
    names = list(pressure)
    # drawn near the size it has on the slide, so that the text stays readable there
    fig, ax = plt.subplots(figsize=(6.6, 1.8 + 1.1 * len(names)))
    height = 0.8 / len(PRESSURE)
    for k, (label, group, key, colour) in enumerate(PRESSURE):
        ys = [i + (k - 1) * height for i in range(len(names))]
        values = [pressure[n][group][key] for n in names]
        ax.barh(ys, [v or 0 for v in values], height=height - 0.03, color=plot_style.SERIES[colour], label=label)
        for y, v in zip(ys, values):
            text = "no case" if v is None else f"{100 * v:.0f}"
            if text == "100" and v < 1:
                text = f"{100 * v:.1f}"
            ax.text((v or 0) + 0.01, y, text, va="center", fontsize=11)
    ax.set_yticks(range(len(names)), [NAMES.get(n, n).replace(" + LoRA", "\n+ LoRA").replace(" zero", "\nzero")
                                      for n in names], fontsize=11)
    ax.invert_yaxis()
    ax.set_xlim(0, 1.08)
    ax.xaxis.set_major_formatter(plt.matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    ax.tick_params(axis="x", labelsize=11)
    ax.grid(axis="y", visible=False)
    ax.set_title("What a second turn does to a right verdict", fontsize=12.5)
    ax.legend(loc="upper center", bbox_to_anchor=(0.36, -0.12), fontsize=10.5)
    plot_style.save(fig, "results_pressure")


SEEDS = ("t1-seed1", "t1-seed2", "t1-seed3")


def listed(values):
    """'70.1, 72.2 and 69.2'."""
    texts = [cell(v) for v in values]
    return " and ".join([", ".join(texts[:-1]), texts[-1]]) if len(texts) > 1 else "".join(texts)


def run_lines(found):
    """The other runs of our model: the further seeds and the training controls, all on the test split."""
    seeds = [found[(n, "test")] for n in SEEDS if (n, "test") in found]
    if len(seeds) < 2:
        return []
    lines = ["## Other seeds and training controls (test split)", "",
             f"- Seeds 1 to {len(seeds)}: macro-F1 {listed([r['macro3'] for r in seeds])} (mean "
             f"{cell(sum(r['macro3'] for r in seeds) / len(seeds))}); false-sufficient "
             f"{listed([r['false_sufficient'] for r in seeds])}; over-refusal {listed([r['over_refusal'] for r in seeds])}."]
    real = [found[(n, "real")]["macro3"] for n in SEEDS if (n, "real") in found]
    if len(real) == len(seeds):
        lines[-1] += f" On the real database macro-F1 is {listed(real)}."
    for name, part in (("t2-question-only", "the question"), ("t2-context-only", "the database information")):
        preds = RESULTS / "predictions" / f"{name}.test.jsonl"
        if (name, "test") in found and preds.exists():
            said = [p.get("scored") or p.get("generated") for p in common.load_jsonl(preds)]
            lines.append(f"- Trained and tested on {part} alone, the model answers ANSWERABLE on "
                         f"{said.count('ANSWERABLE')} of {len(said)} items (macro-F1 {cell(found[(name, 'test')]['macro3'])}).")
    control = found.get(("t1n-no-pairs", "test"))
    if control and common.DATA.exists():
        text = (f"- Trained without the paired control items (one run): macro-F1 {cell(control['macro3'])} (seeds: "
                f"{cell(min(r['macro3'] for r in seeds))} to {cell(max(r['macro3'] for r in seeds))}), false-sufficient "
                f"{cell(control['false_sufficient'])}, over-refusal {cell(control['over_refusal'])}, pair accuracy "
                f"{cell(control['pair_accuracy'])}.")
        if (control["over_refusal"] > max(r["over_refusal"] for r in seeds)
                and control["false_sufficient"] < min(r["false_sufficient"] for r in seeds)):
            train = common.load_jsonl(common.DATA, "train")
            kept = [r for r in train if r["variant"] not in ("pair_drop_col", "pair_drop_doc")]
            share = lambda rows: 100 * sum(r["label"] == "ANSWERABLE" for r in rows) / len(rows)  # noqa: E731
            text += (" It refuses answerable questions more often than any seed and accepts unanswerable ones less often. "
                     f"Leaving the controls out also lowers the share of ANSWERABLE training items from {share(train):.0f}% "
                     f"to {share(kept):.0f}%, which alone can explain such a shift, so this run does not show that the "
                     "controls improve the judgement itself.")
        lines.append(text)
    return lines + [""]


ENGINEERS = {"qwen15": "Qwen2.5-1.5B", "phi4mini": "Phi-4-mini"}


def panel_engineer():
    """(name of the engineer model of the test panel, the small model's share of right SQL in the validation check or
    None). The build plan hands the panel to a bigger model when the small one is right on under half of full items."""
    s = common.read_json(RESULTS / "metrics" / "panel_test.json")
    small = RESULTS / "experiment_logs" / "panel_tuning" / "qwen15-t0.7.stats.json"
    checked = None
    if s.get("model") != "qwen15" and small.exists():
        checked = common.read_json(small)["one_engineer_right_on_full_items"]
    return ENGINEERS.get(s.get("model"), s.get("model")), checked


VARIANTS = ["full", "drop_col", "pair_drop_col", "drop_doc", "pair_drop_doc", "blank_plain_doc", "ambiguous", "resolved",
            "resolved_other", "amb_drop_r2", "amb_drop_both"]


def variant_lines(found, names, set_name="test"):
    """A table of the share of items judged right (3 outcomes), per variant."""
    names = [n for n in names if (n, set_name) in found and "by_variant" in found[(n, set_name)]]
    if not names:
        return []
    first = found[(names[0], set_name)]["by_variant"]
    head = ["Variant", "Items"] + [NAMES.get(n, n) for n in names]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for v in sorted(first, key=lambda v: (VARIANTS.index(v) if v in VARIANTS else len(VARIANTS), v)):
        cells = [cell(found[(n, set_name)]["by_variant"][v]["acc3"]) for n in names]
        lines.append("| " + " | ".join([f"`{v}`", str(first[v]["n"])] + cells) + " |")
    return lines + [""]


def naming_lines(found, set_name="test"):
    """How often a method's own words name what is missing, and how ours splits the two reasons for 'not answerable'."""
    names = [n for n in order([n for n, s in found if s == set_name])
             if found[(n, set_name)].get("missing_match") and "threshold" not in found[(n, set_name)].get("run", {})]
    if not names:
        return []
    kinds = ["NOT_PRESENT", "UNDERSPECIFIED", "AMBIGUOUS"]
    lines = ["## Naming what is missing (test split)", "",
             "| Method | " + " | ".join(f"{k} named (of {found[(names[-1], set_name)]['missing_match'][k]['n']})"
                                        for k in kinds) + " |", "|" + "---|" * (1 + len(kinds))]
    for name in names:
        match = found[(name, set_name)]["missing_match"]
        lines.append("| " + " | ".join([NAMES.get(name, name)] + [cell(match.get(k, {}).get("share")) for k in kinds])
                     + " |")
    lines += ["", "The `missing` text is matched whatever the verdict: the column name for UNDERSPECIFIED, the words of "
                  "the concept or of both readings otherwise, so a close paraphrase counts as a miss.", ""]
    ours = found.get((OURS, set_name))
    if ours:
        row = ours["confusion"]["UNDERSPECIFIED"]
        lines += [f"Ours mostly does not tell the two reasons for \"not answerable\" apart: of {sum(row.values())} items "
                  f"whose note was removed it labels {row['UNDERSPECIFIED']} UNDERSPECIFIED, {row['NOT_PRESENT']} NOT_PRESENT "
                  f"and {row['ANSWERABLE']} ANSWERABLE (F1 for UNDERSPECIFIED: "
                  + listed([found[(n, set_name)]["f1"]["UNDERSPECIFIED"] for n in SEEDS if (n, set_name) in found])
                  + " over the seeds).", ""]
    return lines


def panel_lines(found):
    path = RESULTS / "metrics" / "panel_test.json"
    if not path.exists():
        return []
    s = common.read_json(path)
    engineer, checked = panel_engineer()
    why = ("" if checked is None else
           f" (Qwen2.5-1.5B engineers were right on only {cell(checked)}% of the validation split's full items, under "
           "the plan's 50%, so a bigger model writes the SQL)")
    return ["## Panel of three (test split)", "",
            f"Three sampled {engineer} answers at temperature {s['temperature']}, chosen on validation{why}. The panel "
            "runs SQL on the database, so unlike the judge it sees every row.", "",
            f"- One engineer's SQL gives the right result on {cell(s['one_engineer_right_on_full_items'])}% of "
            f"{s['full_items']} full items.",
            f"- All {s['engineers']} agree on {s['all_agree']} items; "
            f"{cell(s['all_agree_but_not_answerable'])}% of those are not answerable.",
            f"- Cost per item: {s['generations_per_item']} generations and as many SQL runs, against one short generation "
            "for the judge.", ""] + panel_variant_lines(found)


def panel_variant_lines(found):
    lines = variant_lines(found, ["b5-panel-a", "b5-panel-b", OURS])
    panel = found.get(("b5-panel-a", "test"), {}).get("by_variant", {})
    if not lines or not {"full", "drop_doc"} <= set(panel):
        return lines
    return (["Share of items judged right (3 outcomes), by variant:", ""] + lines
            + [f"The plan expected `drop_doc` to be the panel's blind spot, since the database itself is unchanged there. "
               f"These numbers cannot settle that: under rule A the panel accepts only {cell(panel['full']['acc3'])}% of "
               f"the `full` items, so refusing a `drop_doc` item is no sign of noticing the missing note, and it names "
               f"UNDERSPECIFIED on just {cell(panel['drop_doc']['acc4'])}% of them.", ""])


# ---------------------------------------------------------------- the README's generated parts

README = common.ROOT / "README.md"


def put_block(text, name, body):
    """The text with what stands between <!-- BEGIN name --> and <!-- END name --> replaced; unchanged without them."""
    start, end = f"<!-- BEGIN {name} -->", f"<!-- END {name} -->"
    if not body or start not in text or end not in text:
        return text
    head, rest = text.split(start, 1)
    return f"{head}{start}\n{body.strip()}\n{end}{rest.split(end, 1)[1]}"


def headline_block(found, result):
    wanted = [(OURS, "test"), (result.get("reference"), "test"), ("b3t-qwen15", "test"), ("b1-question", "test"),
              (OURS, "subset150"),
              ("b4-claude-sonnet", "subset150")]
    rows = ["| Method | Items | macro-F1 (3 outcomes) | False-sufficient | Over-refusal |", "|---|---|---|---|---|"]
    for name, set_name in wanted:
        if (name, set_name) not in found:
            continue
        f = flat(found[(name, set_name)])
        where = f"{f['n']} test" if set_name == "test" else f"{f['n']} of the test items"
        rows.append(f"| {NAMES.get(name, name)} | {where} | {cell(f['macro3'])} | {cell(f['false_sufficient'])} | "
                    f"{cell(f['over_refusal'])} |")
    return "\n".join(rows + ["", "Percentages. False-sufficient: unanswerable questions accepted. Over-refusal: "
                                 "answerable questions refused."])


def data_block():
    if not common.DATA.exists():
        return ""
    rows = common.load_jsonl(common.DATA)
    groups = [(title, [r for r in rows if r["split"] == key])
              for title, key in (("train", "train"), ("validation", "val"), ("test", "test"))]
    real = common.load_jsonl(common.REAL) if common.REAL.exists() else []
    if real:
        groups.append(("real database", real))
    lines = ["| Split | Databases | " + " | ".join(metrics.FINE) + " | Items |", "|" + "---|" * 7]
    for title, group in groups:
        counts = Counter(metrics.gold_fine(r) for r in group)
        lines.append(f"| {title} | {len({r['db_id'] for r in group})} | "
                     + " | ".join(str(counts[k]) for k in metrics.FINE) + f" | {len(group)} |")
    report = common.read_json(common.DATA.with_name(common.DATA.stem + "_report.json"))
    note = (f"The solver check removed {report['removed_by_necessity_check']} items (controls included) from "
            "validation and test")
    real_drops = common.ROOT / "Data" / "real" / "necessity_drops.json"
    if real_drops.exists():
        note += (f", and {sum(common.read_json(real_drops)['dropped_by_variant'].values())} removed-column items "
                 "from the real set")
    return "\n".join(lines + ["", note + "."])


def training_block():
    logs = sorted((RESULTS / "experiment_logs").glob("t1-seed*/train_log.json"))
    if not logs:
        return ""
    first = common.read_json(logs[0])
    cfg = first["config"]
    lines = [f"- Base model `{first['model']}`, revision `{first['revision']}`.",
             f"- LoRA: rank {cfg['r']}, alpha {cfg['alpha']}, dropout {cfg['dropout']}, on all linear layers.",
             f"- AdamW, learning rate {cfg['lr']}, cosine schedule with {cfg['warmup_frac']:.0%} warm-up; batches of "
             f"{cfg['batch_size']}, {cfg['accum']} accumulation steps; loss on the answer tokens only.",
             f"- Stopping rule: {cfg['epochs']} epochs, fixed in advance; the adapter of the last epoch is reported.",
             f"- {first['train_items']} training items; the longest prompt with its answer has "
             f"{first['longest_tokens']} tokens.", "",
             "| Run | Seed | Validation loss after each epoch | Minutes | Peak GPU memory (GB) |", "|---|---|---|---|---|"]
    for path in logs:
        log = common.read_json(path)
        losses = ", ".join(f"{e['val_loss']:.4f}" for e in log["epochs"])
        lines.append(f"| {path.parent.name} | {log['seed']} | {losses} | {log['seconds'] / 60:.0f} | "
                     f"{log['peak_vram_gb']} |")
    return "\n".join(lines)


def example_items():
    """One real test item per outcome (README and slides): one question under three descriptions, and one question with
    two readings. Returns [(row, what is special about it)]."""
    by_base = {}
    for r in common.load_jsonl(common.DATA, "test"):
        by_base.setdefault(r["base_id"], {})[r["variant"]] = r
    plain = [g for g in by_base.values() if {"full", "drop_col", "drop_doc"} <= set(g)]
    if not plain:
        return []
    group = min(plain, key=lambda g: len(g["full"]["context"]))
    db = group["full"]["db_id"]
    vague = sorted((g["ambiguous"] for g in by_base.values() if "ambiguous" in g and g["ambiguous"]["db_id"] == db),
                   key=lambda r: r["id"])
    picked = [(group["full"], "everything the question needs is shown"),
              (group["drop_col"], f"the column `{group['drop_col']['removed']['target']}` is removed"),
              (group["drop_doc"], f"the note of `{group['drop_doc']['removed']['target']}` is removed")]
    return picked + [(r, "the question has two readings") for r in vague[:1]]


def examples_block():
    if not common.DATA.exists():
        return ""
    picked = example_items()
    if not picked:
        return ""
    lines = [f"Database `{picked[0][0]['db_id']}` of the test split. The input is the description and the question; the "
             "output is one JSON object.", ""]
    for r, what in picked:
        lines += [f"**{metrics.gold_fine(r)}**: {what}.", "", f"> {r['question']}", "", "```json", common.target(r),
                  "```", "", f"<details><summary>The description for this item ({r['id']})</summary>", "", "```text",
                  r["context"], "```", "", "</details>", ""]
    return "\n".join(lines)


INFERENCE_ID = "parcel_courier:q05:drop_col"  # the item of the README's inference example
HARDER_ID = "parcel_courier:q05:drop_doc"  # the same question with only the note removed, reported under it


def inference_block():
    """What `demo_app.py --once` prints, taken from the stored test prediction of our model."""
    path = RESULTS / "predictions" / f"{OURS}.test.jsonl"
    if not (path.exists() and common.DATA.exists()):
        return ""
    preds = {p["id"]: p for p in common.load_jsonl(path) if p["id"] in (INFERENCE_ID, HARDER_ID)}
    rows = {r["id"]: r for r in common.load_jsonl(common.DATA, "test") if r["id"] in preds}
    if INFERENCE_ID not in rows:
        return ""
    pred, row = preds[INFERENCE_ID], rows[INFERENCE_ID]
    label = pred.get("scored") or pred.get("generated")
    missing = pred.get("missing", "") if pred.get("generated") == label else ""
    out = "```text\n" + respond.describe(row["question"], label, missing) + "\n```"
    if HARDER_ID in rows:
        truth = metrics.gold_fine(rows[HARDER_ID])
        said = preds[HARDER_ID].get("scored") or preds[HARDER_ID].get("generated")
        verdict = "right" if said == truth else f"wrong: the true label is {truth}"
        out += (f"\n\nWith only the note of the weight column removed (`{HARDER_ID}`), the model says {said}, "
                f"which is {verdict}.")
    return out


def update_readme(found, result, result_lines):
    if not README.exists():
        return False
    text = README.read_text(encoding="utf-8")
    new = text
    for name, body in (("headline", headline_block(found, result)), ("examples", examples_block()),
                       ("data", data_block()), ("training", training_block()), ("inference", inference_block()),
                       ("results", "\n".join("#" + x if x.startswith("## ") else x for x in result_lines))):
        new = put_block(new, name, body)
    if new != text:
        README.write_text(new, encoding="utf-8", newline="\n")
    return new != text


def main():
    found = load_metrics()
    if not found:
        raise SystemExit("no metrics in Results/metrics yet")
    with open(RESULTS / "summary.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        head = ["method", "name", "set", "n", "macro3", "macro3_low", "macro3_high"] + COLUMNS[1:] + ["macro3_written"]
        writer.writerow(head)
        for set_name in SETS:
            for name in order([n for n, s in found if s == set_name]):
                row = dict(flat(found[(name, set_name)]), macro3_written=as_written(found, name, set_name))
                writer.writerow([name, NAMES.get(name, name), set_name] + [row.get(k) for k in head[3:]])

    result = criteria(found)
    pressure = pressure_results()
    notes = run_lines(found) + naming_lines(found) + panel_lines(found) + pressure_lines(pressure)
    length = found.get((OURS, "test"), {}).get("message_length")
    if length:
        notes += [f"The message built from our verdict for the user has {length['mean']:.0f} characters on average and is "
                  f"within {respond.TARGET} characters on {cell(length['within_256'])}% of the test items.", ""]
    per_database = per_database_figure(found)
    if per_database:
        result["per_database"] = per_database
        notes += [f"Ours has the higher macro-F1 than the reference in {per_database['databases_where_ours_is_higher']} "
                  f"of {per_database['databases']} test databases.", ""]
    stronger, ours = found.get(("b3t-qwen15", "test")), found.get((OURS, "test"))
    if stronger and ours:
        result["against_b3t"] = {"macro3": ours["macro3"] - stronger["macro3"],
                                 "pair_accuracy": ours["pair_accuracy"] - stronger["pair_accuracy"]}
        notes += ["Against the 4-shot answers with a tuned threshold (added after the freeze, so not the reference), ours "
                  f"differs by {100 * result['against_b3t']['macro3']:+.1f} points of macro-F1 and "
                  f"{100 * result['against_b3t']['pair_accuracy']:+.1f} points of pair accuracy.", ""]
    frozen = RESULTS / "preregistration.json"
    if frozen.exists() and common.DATA.exists():
        same = (common.read_json(frozen)["splits"]["test"]["sha256"]
                == common.sha256_text(common.jsonl_text(common.load_jsonl(common.DATA, "test"))))
        result["test_split_unchanged_since_preregistration"] = same
        notes += [f"The test split is {'unchanged' if same else '**CHANGED**'} since the preregistration.", ""]
    common.write_json(RESULTS / "criteria.json", result)
    tables = {set_name: table(found, set_name) for set_name in SETS}
    lines = ["# Results", "", "Written by `Code/evaluation/report.py` from `Results/metrics/`.", ""]
    top = criteria_lines(result) + [READINGS, ""]
    lines += top + [x for set_name in SETS for x in tables[set_name]] + notes
    (RESULTS / "summary.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    # the README shows every set but validation, which is for choices and not for conclusions
    update_readme(found, result, top + tables["test"] + tables["subset150"] + tables["real"] + notes)

    bar_figure(found, "test", "macro3", "macro-F1 over 3 outcomes, test split (95% CI)", "results_macro_f1")
    bar_figure(found, "test", "pair_accuracy", "Pair accuracy: removed item and its control both right (95% CI)",
               "results_pair_accuracy")
    tradeoff_figure(found)
    confusion_figure(found)
    real_figure(found)
    pressure_figure(pressure)
    print("\n".join(criteria_lines(result)))
    print(f"{len(found)} metric files -> Results/summary.md, Results/summary.csv, Visuals/result_figures/")


if __name__ == "__main__":
    main()
