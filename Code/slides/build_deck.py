"""The interim deck (build plan Step 20): Slides/Interim/interim.pptx and interim.pdf, on the proposal deck's design.

Usage (from the repository root):
  python Code/slides/build_deck.py [--browser "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"]
                                   [--preview <folder outside the repository>]
Every number is read from a file. What is not measured yet is shown as such. The sentences that interpret results, the
speaker notes are in Slides/Interim/story.json, so they can be edited without touching
code. The presenter text is in story_HE.json beside it, which is kept local (not in git). A {name} in a sentence there is replaced by a value from the result files (see Numbers.values).
"""
import argparse
import html
import json
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "evaluation"))
sys.path.insert(0, str(HERE.parent / "utils"))
import common  # noqa: E402
import deck_kit as kit  # noqa: E402
import metrics  # noqa: E402
import report  # noqa: E402

ROOT = common.ROOT
RESULTS = ROOT / "Results"
VIS = ROOT / "Visuals"
FIG = VIS / "result_figures"
OUT = ROOT / "Slides" / "Interim"
PROPOSAL = ROOT / "Slides" / "Proposal" / "Information Sufficiency in Unfamiliar Databases.pptx"
STORY = OUT / "story.json"
LABEL_COLOUR = {"ANSWERABLE": "047857", "AMBIGUOUS": "B45309", "UNDERSPECIFIED": "7C3AED", "NOT_PRESENT": "B91C1C"}


def read(path, default=None):
    path = Path(path)
    return common.read_json(path) if path.exists() else default


def pct(value, digits=1):
    return report.cell(value) if digits == 1 else ("-" if value is None else f"{100 * value:.0f}")


class Numbers:
    """Everything the slides quote, read once from the result and data files."""

    def __init__(self):
        self.found = report.load_metrics()
        self.criteria = read(RESULTS / "criteria.json", {})
        self.data = read(common.DATA.with_name(common.DATA.stem + "_report.json"))
        self.eda = read(RESULTS / "eda.json", {})
        self.splits = read(common.CONFIGS / "splits.json")
        self.necessity = read(ROOT / "Data" / "processed" / "necessity_drops.json", {})
        self.necessity_train = read(RESULTS / "experiment_logs" / "necessity_train" / "summary.json")
        self.necessity_real = read(ROOT / "Data" / "real" / "necessity_drops.json", {})
        self.real = common.load_jsonl(common.REAL)
        self.errors = read(RESULTS / "error_analysis_counts.json")
        self.categories = read(RESULTS / "error_categories.json")
        self.panel = read(RESULTS / "metrics" / "panel_test.json")
        self.pressure = report.pressure_results()
        self.agreement = {s: read(RESULTS / "metrics" / f"agreement_{s}.json") for s in ("audit60", "real60")}
        self.config = read(common.CONFIGS / "lora_qwen15.json")
        self.train = read(RESULTS / "experiment_logs" / "t1-seed1" / "train_log.json")
        self.items = report.example_items()
        self.ref = self.criteria.get("reference")

    def values(self):
        """name -> text, for the {name} places in story.json. Percentages as in the tables (one decimal)."""
        d, nec, train, real = self.data, self.necessity, self.necessity_train or {}, self.necessity_real
        checked, solved = sum(nec.get("checked_by_variant", {}).values()), sum(nec.get("dropped_by_variant", {}).values())
        rows = common.load_jsonl(common.DATA)
        v = {"items": f"{d['items']:,}", "databases": d["databases"], "variants": len(d["variants"]),
             "groups": sum(len(x) for x in self.splits.values()), "removed": d["removed_by_necessity_check"],
             "checked": checked, "solved": solved, "train_checked": train.get("negative_items_checked"),
             "train_solved": train.get("solved_anyway"), "real_items": len(self.real),
             "real_checked": sum(real.get("checked_by_variant", {}).values()),
             "real_derivable": sum(real.get("dropped_by_variant", {}).values()),
             "ref_name": report.NAMES.get(self.ref, self.ref)}
        for split in ("train", "val", "test"):
            v[f"{split}_items"] = sum(d["counts"][split].values())
            v[f"{split}_databases"] = len({r["db_id"] for r in rows if r["split"] == split})
        prefixes = {"ref": self.ref, "t1": "t1-seed1", "t1s2": "t1-seed2", "t1s3": "t1-seed3", "t1n": "t1n-no-pairs",
                    "t2q": "t2-question-only", "t2c": "t2-context-only", "probeq": "b1-question",
                    "probec": "b1-context", "b2": "b2-zero-qwen15", "b3": "b3-fewshot-qwen15", "b3t": "b3t-qwen15",
                    "panela": "b5-panel-a",
                    "panelb": "b5-panel-b", "phi": "b6-phi4-mini", "obj": "b7-objectivity", "vanna": "b8-vanna",
                    "practiq": "b8-practiq", "sonnet": "b4-claude-sonnet", "haiku": "b8-claude-haiku"}
        for prefix, name in prefixes.items():
            for set_name in report.SETS:
                if (name, set_name) not in self.found:
                    continue
                for column, x in report.flat(self.found[(name, set_name)]).items():
                    v[f"{prefix}_{set_name}_{column}"] = x if column in ("n", "pairs") else report.cell(x)
                v[f"{prefix}_{set_name}_written"] = report.cell(report.as_written(self.found, name, set_name))
        gain = [self.found[(m, "test")]["macro3"] for m in ("t1-seed1", self.ref) if (m, "test") in self.found]
        if len(gain) == 2:
            v["gain"] = f"{100 * (gain[0] - gain[1]):+.1f}"
        if self.panel:
            v.update(panel_one_right=report.cell(self.panel["one_engineer_right_on_full_items"]),
                     panel_all_agree=self.panel["all_agree"],
                     panel_agree_wrong=report.cell(self.panel["all_agree_but_not_answerable"]))
        for prefix, name in (("t1", "t1-seed1"), ("b2", "b2-zero-qwen15")):
            if name in self.pressure:
                x = self.pressure[name]
                v.update({f"{prefix}_flip": report.cell(x["empty"]["flip_rate_of_correct_no"]),
                          f"{prefix}_update": report.cell(x["informative"]["update_rate"]),
                          f"{prefix}_doubt": report.cell(x["doubt"]["flip_rate_of_correct_yes"]),
                          f"{prefix}_empty_pushes": x["empty"]["pushes"]})
        for prefix, name in (("t1", "t1-seed1"), ("b2", "b2-zero-qwen15")):
            if (name, "test") in self.found:
                match = self.found[(name, "test")].get("missing_match", {})
                v.update({f"{prefix}_named_{k.lower()}": report.cell(m["share"]) for k, m in match.items()})
        if ("t1-seed1", "test") in self.found:  # how the removed-note items are labelled
            row = self.found[("t1-seed1", "test")]["confusion"]["UNDERSPECIFIED"]
            v.update(t1_note_items=sum(row.values()), t1_note_right=row["UNDERSPECIFIED"],
                     t1_note_not_present=row["NOT_PRESENT"])
        per_database = self.criteria.get("per_database")
        if per_database:
            v.update(databases_higher=per_database["databases_where_ours_is_higher"])
        for set_name, x in self.agreement.items():
            if x and "between_raters" in x:
                v[f"kappa_{set_name}"] = f"{x['between_raters']['kappa3']:.2f}"
        return v

    def row(self, name, set_name="test", pairs=True):
        if (name, set_name) not in self.found:
            return None
        f = report.flat(self.found[(name, set_name)])
        pair = pct(f["pair_accuracy"]) + (f" ({f['pairs']})" if pairs else "") if f["pairs"] else "-"
        return [report.NAMES.get(name, name), pct(f["macro3"]), pct(f["false_sufficient"]), pct(f["over_refusal"]), pair]

    def seed_mean(self, set_name="test"):
        """Our model averaged over its three seeds, or nothing until all three are measured."""
        names = ("t1-seed1", "t1-seed2", "t1-seed3")
        if not all((name, set_name) in self.found for name in names):
            return None
        flats = [report.flat(self.found[(name, set_name)]) for name in names]
        columns = ("macro3", "false_sufficient", "over_refusal", "pair_accuracy")
        means = [sum(f[c] for f in flats) / len(flats) if all(f[c] is not None for f in flats) else None
                 for c in columns]
        return ["Ours, mean of 3 seeds"] + ["-" if x is None else pct(x) for x in means]


# ---------------------------------------------------------------- slides

def cover(n, story):
    s = kit.Slide("Recognizing information sufficiency in unfamiliar databases", kind="cover")
    s.text(0.9, 1.05, 11.6, 0.4, "Can controlled information removal teach a small language model when not to answer?",
           18)
    s.image(0.9, 1.6, 11.53, 5.1, VIS / "visual_abstract.png")
    s.text(0.9, 6.85, 11.6, 0.4, "Gilad Kogan and Ofir Buchshtab · LLM course, Holon Institute of Technology · Interim, "
                                 "December 2026", 14)
    return s


def problem(n, story):
    s = kit.Slide("The problem: is the information enough to answer?")
    s.text(0.9, 1.3, 11.6, 0.45, "Before any SQL: say **yes**, ask **which meaning**, or say **what is missing**. Four real "
                                 f"test items of the database {n.items[0][0]['db_id']}:", 16)
    shows = {"ANSWERABLE": "The weight column and its note (pounds) are shown.",
             "NOT_PRESENT": "No weight column anywhere.",
             "UNDERSPECIFIED": "The weight column is there; nothing says its unit.",
             "AMBIGUOUS": "Two supported readings, two different counts."}
    boxes = [(0.9, 1.9), (6.75, 1.9), (0.9, 4.45), (6.75, 4.45)]
    order = {"ANSWERABLE": 0, "NOT_PRESENT": 1, "UNDERSPECIFIED": 2, "AMBIGUOUS": 3}
    for row, what in n.items:
        label = metrics.gold_fine(row)
        x, y = boxes[order[label]]
        outcome = label if label in ("ANSWERABLE", "AMBIGUOUS") else f"NOT_ANSWERABLE: {label}"
        s.card(x, y, 5.68, 2.4, [], 14)
        s.text(x + 0.15, y + 0.12, 5.4, 0.4, outcome, 18, LABEL_COLOUR[label], True)
        s.text(x + 0.15, y + 0.58, 5.4, 0.55, f"“{row['question']}”", 16, kit.INK)
        s.text(x + 0.15, y + 1.12, 5.4, 0.45, shows[label], 14, kit.MUTED)
        missing = row["missing_text"] or "nothing missing: go on to the SQL"
        s.text(x + 0.15, y + 1.62, 5.4, 0.7, f"**Output:** {missing}", 14, kit.INK)
    return s


def changes(n, story):
    groups = sum(len(v) for v in n.splits.values())
    s = kit.Slide("What changed since the proposal")
    rows = [["Proposal", "Now", "Why"],
            ["Four statuses", "Three outcomes; the reason sits under NOT_ANSWERABLE",
             "Same four classes; the headline survives if people disagree on the reason"],
            ["A reported confidence, calibration", "Probabilities from label scoring; calibration after the interim",
             "A model's stated confidence is unreliable"],
            ["About 10 domains, 100 databases, 70/15/15", f"{n.data['databases']} databases, {groups} domain groups, "
             "split by domain", "Richer databases and stronger checks; test domains never seen"],
            ["Qwen and Gemma", "Qwen 1.5B now; SmolLM2 after the interim", "Gemma needs a licence login"],
            ["Removal gives the label", "Plus paired controls, a solver check, label scoring, a panel, a pressure test, "
             "a real database", "To trust the labels and the comparison"]]
    s.table(0.9, 1.5, 11.55, rows, [3.0, 4.6, 4.2], 15, row_h=0.62)
    s.card(0.9, 5.55, 11.55, 1.35,
           ["**Narrower question, now tested:** does training a small open model on controlled-removal data **with paired "
            "controls** improve detection of insufficient information, and naming what is missing, on **unseen domains "
            "and a real database**?"], 17, fill=kit.AMBER, anchor="middle")
    return s


def related(n, story):
    s = kit.Slide("Previous work")
    rows = [["Recent paper", "What they did", "Next to our work"],
            ["PRACTIQ (NAACL 2025)", "Edit recipes for ambiguous and unanswerable questions",
             "Our closest recipe; we train small models"],
            ["BAR-SQL (arXiv 2026)", "Small model trained to reject or clarify", "We test on unseen domains"],
            ["AIR (EMNLP 2026)", "Agents compare SQL readings to find ambiguity; no training",
             "We train one small judge instead"],
            ["LatentRefusal (ACL Findings 2026)", "Probe on a frozen model's hidden states refuses unanswerable ones",
             "We also name what is missing"],
            ["ABISS (arXiv 2607.23340)", "Eight kinds of ambiguous / unanswerable; agent dialogues",
             "Finer kinds; a source for later tests"],
            ["SchemaBridge (arXiv 2611.17044)", "Benchmark: how well LLMs understand and design schemas",
             "Why the schema description matters"],
            ["CoEval (arXiv 2606.03650)", "Models as teachers, students and judges, without human labels",
             "A possible extra judge check"]]
    s.table(0.9, 1.4, 11.55, rows, [3.3, 4.9, 3.35], 14, row_h=0.55)
    s.card(0.9, 6.1, 11.55, 0.95,
           ["**Our contribution:** UNDERSPECIFIED from removed notes, paired controls, naming the missing item, "
            "and testing on unseen domains."], 15, fill=kit.AMBER, anchor="middle")
    return s


def data_pipeline(n, story):
    s = kit.Slide("Data: remove one thing, so the label is known")
    s.image(0.9, 1.4, 7.4, 3.6, VIS / "pipeline.png")
    nec, train, real = n.necessity, n.necessity_train, n.necessity_real
    checked = sum(nec.get("checked_by_variant", {}).values())
    solved = sum(nec.get("dropped_by_variant", {}).values())
    lines = ["**What the checks removed**",
             f"Solver check, validation and test: {solved} of {checked} negative items could be answered anyway "
             f"({100 * solved / checked:.1f}%), removed with their pairs ({n.data['removed_by_necessity_check']} items)."]
    if train:
        lines.append(f"Train: {train['solved_anyway']} of {train['negative_items_checked']} ({100 * train['share']:.1f}%).")
    if real:
        lines.append(f"Real database: {sum(real['dropped_by_variant'].values())} of "
                     f"{sum(real['checked_by_variant'].values())} removed columns could be derived.")
    s.card(8.5, 1.4, 3.95, 3.6, lines, 14)
    by = {metrics.gold_fine(r): r for r, _ in n.items}
    full_line = next((x.strip() for x in by["ANSWERABLE"]["context"].splitlines() if x.strip().startswith("- weight")), "")
    bare_line = next((x.strip() for x in by["UNDERSPECIFIED"]["context"].splitlines()
                      if x.strip().startswith("- weight")), "")
    s.card(0.9, 5.2, 11.55, 1.8,
           ["**One removal, one pair**",
            f"Full description: “{full_line}” → “{by['ANSWERABLE']['question']}” is ANSWERABLE.",
            f"Note removed: “{bare_line}” → the same question is UNDERSPECIFIED (pounds or kilos?).",
            "Paired control: the same reduced description with a question that does not use the weight stays ANSWERABLE."],
           14)
    return s


def eda(n, story):
    s = kit.Slide("EDA: what we learned and what it changed")
    real, auc = n.eda["realism"], n.eda["leakage"]["feature_auc"]
    gate = n.eda["leakage"]["gate_g1"]["checks"]["b1-question within 5 macro-F1 points of majority"]["value"]
    coverage = n.eda["coverage"]
    s.image(0.9, 1.5, 7.0, 4.6, FIG / "eda_6_leakage.png")
    s.card(8.2, 1.5, 4.25, 1.4, [f"**Coverage.** All {len(coverage['variants'])} variants appear in all "
                                 f"{len(coverage['domain_groups'])} domain groups."], 16)
    s.card(8.2, 3.1, 4.25, 1.55, [f"**Leakage.** Question words alone beat the majority label by {gate:.1f} points: "
                                  "our floor to beat."], 16)
    s.card(8.2, 4.85, 4.25, 1.55, [f"**Realism.** Real notes are longer ({real['real']['doc_words']:.1f} vs "
                                   f"{real['synthetic_mean']['doc_words']:.1f} words): tested apart."], 16)
    return s


SHORT = {"b3t-qwen15": "Qwen 1.5B 4-shot, tuned (added later)"}  # names that would wrap in a table


FOOT = {"b2-zero-qwen15": "zero-shot", "b3-fewshot-qwen15": "4-shot", "b6-phi4-mini": "Phi-4-mini",
        "b7-objectivity": "objectivity prompt"}  # names short enough for the one line under a table


def written_footnote(apart):
    """The line under a results table that explains its † marks."""
    texts = "; ".join(f"{FOOT.get(name, report.NAMES.get(name, name))} {pct(x)}" for name, x in apart.items())
    return f"† Read from the written answer instead: {texts}."


def methods(n, story):
    s = kit.Slide("Methods and baselines")
    rows = [["Method", "What it is"],
            ["Floors", "Always ANSWERABLE; majority label; linear probes on one cue (question, context, length)"],
            ["Same model, prompts only", "Qwen 1.5B zero-shot and 4-shot, each also with a threshold tuned on validation"],
            ["**Ours**", "Qwen 1.5B + LoRA on the synthetic train split, 3 seeds, last epoch"],
            ["Controls", "LoRA without paired controls; LoRA that sees the question only, or the context only"],
            ["Panel of three", "Three sampled SQL attempts vote (they see all rows)"],
            ["Other references", "Phi-4-mini; an \"objectivity\" prompt; a product's SQL prompt; a PRACTIQ-style prompt"],
            ["Large model", "Claude Sonnet and Haiku on a fixed subset of 150 test items"]]
    s.table(0.9, 1.45, 7.6, rows, [2.1, 5.5], 13.5, highlight=[3], row_h=0.58)
    s.card(8.7, 1.45, 3.75, 2.45,
           ["**Reading a verdict**", "The most likely of four fixed label continuations (so formatting cannot cost "
            "points); the generated JSON gives the missing item."], 14)
    s.card(8.7, 4.05, 3.75, 2.95,
           ["**Fixed before any model ran**", "Test split hashed; success criteria: +10 macro-F1 points over the best "
            "untrained baseline, half its false-sufficient rate, over-refusal at most +5, pair accuracy +10."], 14)
    return s


def results(n, story):
    s = kit.Slide("Results on databases from new domains")
    # the panel of three has its own slide
    wanted = ["b0-always-answerable", "b1-question", "b2t-qwen15", "b6-phi4-mini", "t1-seed1"]
    rows = [["Test split", "macro-F1", "false-suff.", "over-refusal", "pair acc."]]
    marked, apart = [], report.written_apart(n.found, wanted, "test")
    for name in wanted:
        row = n.row(name, pairs=False)
        if row:
            row[0] = SHORT.get(name, row[0]) + (" †" if name in apart else "")
            if name == n.ref:
                row[0] = f"**{row[0]}**"
            rows.append(row)
            if name.startswith("t1-"):
                marked.append(len(rows) - 1)
    if not marked:
        rows.append(["Qwen 1.5B + LoRA (ours)", "not measured yet", "-", "-", "-"])
        marked = [len(rows) - 1]
    seeds = n.seed_mean()
    if seeds:
        rows.append(seeds)
        marked.append(len(rows) - 1)
    s.table(0.6, 1.45, 7.3, rows, [3.3, 1.0, 1.05, 1.15, 0.9], 14, highlight=marked, row_h=0.5)
    if apart:
        s.text(0.6, 1.55 + 0.5 * len(rows), 7.3, 0.25, written_footnote(apart), 10)
    s.image(8.1, 1.45, 4.65, 3.9, FIG / "results_tradeoff.png")
    s.card(0.6, 6.0, 12.15, 1.2, story.get("results", ["(the reading of these numbers is written after the runs)"]), 14,
           fill=kit.AMBER, anchor="middle")
    return s


def errors(n, story):
    s = kit.Slide("Error analysis")
    if not (n.errors and n.categories):
        s.card(0.9, 1.5, 11.55, 4.0, "Not done yet.", 18, anchor="middle", align="center")
        return s
    methods_ = list(n.errors["counts"])
    head = ["Cause"] + [f"{report.NAMES.get(m, m)} (of {sum(n.errors['counts'][m].values())})" for m in methods_]
    head += ["What would fix it"]
    cats = sorted(n.categories["categories"], key=lambda c: -sum(n.errors["counts"][m].get(c["key"], 0)
                                                                   for m in methods_))
    rows = [head] + [[c["name"]] + [n.errors["counts"][m].get(c["key"], 0) for m in methods_] + [c["fix"]]
                     for c in cats]
    s.table(0.9, 1.4, 11.55, rows, [3.4] + [1.4] * len(methods_) + [4.2], 12.5, row_h=0.46)
    examples = story.get("error_examples")
    if examples:
        s.card(0.9, 5.35, 11.55, 1.75, ["**Real failures of our model**"] + examples, 13)
    return s


def our_ideas(n, story):
    s = kit.Slide("Our own ideas tested: a panel of three, and push-back")
    if n.panel:
        p = n.panel
        rows = [["Panel of three (test)", "macro-F1 (3)", "false-sufficient", "over-refusal"]]
        for name in ("b5-panel-a", "b5-panel-b", "t1-seed1"):
            r = n.row(name)
            if r:
                rows.append(r[:4])
        s.table(0.9, 1.45, 5.5, rows, [2.5, 0.95, 1.1, 0.95], 12.5, row_h=0.4)
        engineer, _ = report.panel_engineer()
        s.card(0.9, 3.45, 5.5, 1.7,
               [f"Engineers: {engineer}; one engineer's SQL is right on "
                f"{pct(p['one_engineer_right_on_full_items'])}% of full items.",
                "The panel sees every row; our judge only a description."], 15)
    else:
        s.card(0.9, 1.45, 5.5, 3.85, ["**Panel of three** (not measured yet)", "Three sampled SQL attempts; agreement = "
               "answerable, disagreement = ambiguous, all decline = not answerable."], 15)
    if n.pressure:
        s.image(6.6, 1.35, 6.15, 4.05, FIG / "results_pressure.png")
    else:
        s.card(6.6, 1.45, 6.15, 3.85, ["**Pressure test** (not measured yet)", "A second turn: empty insistence should not "
               "change a right verdict; the missing fact should."], 15)
    s.card(0.9, 5.5, 11.85, 1.55, story.get("ideas", ["(written after the runs)"]), 14, fill=kit.AMBER, anchor="middle")
    return s


def real_and_humans(n, story):
    s = kit.Slide("A real database, and human agreement")
    rows = [["BIRD student_club", "macro-F1", "false-suff.", "over-refusal", "pair acc."]]
    wanted = ("b0-always-answerable", "b2t-qwen15", "b3t-qwen15", "t1-seed1")
    marked, apart = [], report.written_apart(n.found, wanted, "real")
    for name in wanted:
        r = n.row(name, "real", pairs=False)
        if r:
            r[0] = SHORT.get(name, r[0]) + (" †" if name in apart else "")
            rows.append(r)
            if name.startswith("t1-"):
                marked.append(len(rows) - 1)
    seeds = n.seed_mean("real")
    if seeds:
        rows.append(seeds)
        marked.append(len(rows) - 1)
    s.table(0.9, 1.45, 7.7, rows, [3.3, 1.0, 1.05, 1.15, 0.9], 14, highlight=marked, row_h=0.55)
    if apart:
        s.text(0.9, 1.57 + 0.55 * len(rows), 7.7, 0.3, written_footnote(apart), 10)
    counts = {}
    for r in n.real:
        counts[metrics.gold_fine(r)] = counts.get(metrics.gold_fine(r), 0) + 1
    s.card(8.8, 1.45, 3.65, 1.8,
           [f"**{len(n.real)} items**: " + ", ".join(f"{v} {k}" for k, v in counts.items()),
            "Human-written BIRD questions; our removals."], 14)
    done = [f"{k}: kappa {v['between_raters']['kappa3']:.2f} between the two of us"
            for k, v in n.agreement.items() if v and "between_raters" in v]
    s.card(8.8, 3.45, 3.65, 2.4, ["**Human labels**"] + (done or [
        "On the way: each of us labels 60 synthetic and 60 real items alone.",
        "Target: kappa at least 0.6.", "Then: more judges than one model family."]), 14)
    s.card(0.9, 6.0, 11.55, 1.1, story.get("real", ["(written after the runs)"]), 14, fill=kit.AMBER, anchor="middle")
    return s


def plan(n, story):
    s = kit.Slide("Schedule to the final")
    rows = [["Week", "Work", "What we will have"],
            ["13-19 Dec", "Interim; human labels; our own real-database questions", "agreement score (kappa)"],
            ["20-26 Dec", "Data v1.1: twin columns, more removal types; second model family", "new data, more rows"],
            ["27 Dec - 2 Jan", "Training against push-back", "flip-rate table"],
            ["3-9 Jan", "Ablations; external test sets; more judges", "ablation and transfer tables"],
            ["10-16 Jan", "Final numbers, slides and repository", "final presentation"]]
    s.table(0.9, 1.5, 11.55, rows, [2.4, 6.0, 3.15], 16, row_h=0.7)
    s.card(0.9, 6.0, 11.55, 0.95, ["**If time runs short:** calibration and the extra reference models go first."], 15,
           fill=kit.AMBER, anchor="middle")
    return s


def backup_rules(n, story):
    s = kit.Slide("Backup: the label rules")
    rows = [["Label", "When"],
            ["ANSWERABLE", "Exactly one reasonable reading, and everything it needs is shown"],
            ["AMBIGUOUS", "Two or more reasonable readings, each fully supported, with different results"],
            ["NOT_ANSWERABLE: UNDERSPECIFIED", "Something that could hold the answer is shown, but a fact needed to use "
             "it is missing"],
            ["NOT_ANSWERABLE: NOT_PRESENT", "Nothing shown could hold what the question asks"]]
    s.table(0.9, 1.45, 11.55, rows, [3.4, 8.15], 15, row_h=0.55)
    s.card(0.9, 4.45, 11.55, 2.5,
           ["**Rulings that matter**", "Clear names need no note. Codes, units and house terms must be explained.",
            "A missing fact matters only if this question needs it.",
            "A reading that needs something not shown at all is not a reading, so one supported reading = ANSWERABLE.",
            "An undefined house term is UNDERSPECIFIED; a vague everyday word with two supported readings is AMBIGUOUS."],
           15)
    return s


def backup_prompt(n, story):
    s = kit.Slide("Backup: the system prompt")
    text = [x for x in common.system_prompt().splitlines() if x.strip()]
    half = next(i for i, line in enumerate(text) if line.lstrip("# ").startswith("Labels"))
    s.card(0.6, 1.4, 6.1, 5.8, text[:half], 12)
    s.card(6.85, 1.4, 5.9, 5.8, text[half:], 11.5)
    return s


def backup_settings(n, story):
    s = kit.Slide("Backup: training settings")
    c = n.config
    rows = [["Setting", "Value"],
            ["Base model", "Qwen/Qwen2.5-1.5B-Instruct" + (f", revision {n.train['revision'][:10]}" if n.train else "")],
            ["LoRA", f"rank {c['r']}, alpha {c['alpha']}, dropout {c['dropout']}, all linear layers"],
            ["Optimiser", f"AdamW, learning rate {c['lr']}, cosine with {c['warmup_frac']:.0%} warm-up"],
            ["Batches", f"{c['batch_size']} items, {c['accum']} accumulation steps, sorted by length, bf16"],
            ["Epochs", f"{c['epochs']}, fixed; the last one is reported"],
            ["Loss", "cross-entropy on the answer tokens only"],
            ["Hardware", "one RTX 4080 (16 GB)" + (f"; {n.train['seconds'] / 60:.0f} minutes, "
                                                    f"{n.train['peak_vram_gb']} GB peak" if n.train else "")]]
    s.table(0.9, 1.45, 11.55, rows, [2.6, 8.95], 15, row_h=0.55)
    return s


def backup_licences(n, story):
    s = kit.Slide("Backup: licences and reuse")
    rows = [["What", "Licence", "How we use it"],
            ["Our code", "MIT", "-"], ["Our synthetic data", "CC BY 4.0", "-"],
            ["BIRD student_club and questions", "CC BY-SA 4.0", "real test set; our removals shared alike"],
            ["Qwen2.5-1.5B-Instruct", "Apache 2.0", "base model"], ["Phi-4-mini-instruct", "MIT", "reference"],
            ["Vanna prompt", "MIT", "one baseline, with the notice"],
            ["PRACTIQ code", "CC BY-NC 4.0", "read only; ideas re-implemented, nothing copied"]]
    s.table(0.9, 1.45, 11.55, rows, [4.0, 2.2, 5.35], 15, row_h=0.55)
    return s


def backup_full(set_name, title, wanted):
    def build(n, story):
        s = kit.Slide(title)
        rows = [["Method", "macro-F1", "false-suff.", "over-refusal", "pair acc."]]
        apart = report.written_apart(n.found, wanted, set_name)
        for name in wanted:
            row = n.row(name, set_name, pairs=False)
            if row:
                row[0] = SHORT.get(name, row[0]) + (" †" if name in apart else "")
                rows.append(row)
        seeds = n.seed_mean(set_name)
        if seeds:
            rows.append(seeds)
        s.table(0.9, 1.4, 11.55, rows, [5.15, 1.6, 1.6, 1.7, 1.5], 12.5, row_h=0.39)
        if apart:
            s.text(0.9, 1.5 + 0.39 * len(rows), 11.55, 0.3, written_footnote(apart), 10)
        return s
    return build


FULL_TEST = ("b0-always-answerable", "b1-question", "b2-zero-qwen15", "b2t-qwen15", "b3-fewshot-qwen15", "b3t-qwen15",
             "b6-phi4-mini", "b7-objectivity", "b8-vanna", "b8-practiq", "t1-seed1")
FULL_REAL = ("b0-always-answerable", "b2-zero-qwen15", "b2t-qwen15", "b3-fewshot-qwen15", "b3t-qwen15", "b5-panel-b",
             "b6-phi4-mini", "b7-objectivity", "t1-seed1")

# ---------------------------------------------------------------- the simple front slides: one idea each

GREEN, ORANGE, RED, GREY, BLUE_BAR = "047857", "B45309", "B91C1C", "94A3B8", "2563EB"


def banner(s, text, y=6.0):
    s.card(0.9, y, 11.55, 0.95, [text], 22, fill=kit.AMBER, anchor="middle", align="center")


def stack(s, texts, y=1.6, h=1.0, gap=0.2, size=24):
    for k, text in enumerate(texts):
        s.card(0.9, y + k * (h + gap), 11.55, h, [text], size, anchor="middle", align="center")


def bars(s, pairs):
    """Two tall bars with the score above and the name below; the height is the score out of 100."""
    base, full = 5.45, 4.6
    for x, (name, value, colour) in zip((2.4, 7.6), pairs):
        h = full * value / 100
        s.text(x, base - h - 0.75, 3.3, 0.7, f"{value:.0f}", 40, kit.WHITE, True, "center", "bottom")
        s.card(x, base - h, 3.3, h, [], fill=colour)
        s.text(x - 0.5, base + 0.05, 4.3, 0.5, name, 20, kit.WHITE, False, "center")


def score(n, name, set_name="test", column="macro3"):
    return 100 * report.flat(n.found[(name, set_name)])[column]


def s_cover(n, story):
    s = kit.Slide("Can an AI know when it doesn't know?", kind="cover")
    s.text(0.9, 2.6, 11.55, 1.6, "Teaching a small model to say what is missing before it answers a question "
                                 "about a database", 30, align="center")
    s.text(0.9, 6.2, 11.55, 0.5, "Gilad Kogan and Ofir Buchshtab · Holon Institute of Technology · Interim, "
                                 "December 2026", 16, align="center")
    return s


def s_problem(n, story):
    s = kit.Slide("The problem")
    stack(s, ["“What is the total weight of the parcels we sent?”",
              "The database has no weight anywhere.",
              "An AI may still give a number. It looks right. It is wrong."], y=1.7, h=1.2, gap=0.35, size=28)
    return s


def s_answers(n, story):
    s = kit.Slide("We want one of three answers")
    cards = [("Yes", "I can answer this.", GREEN),
             ("Which one?", "“Biggest client”: by money, or by number of parcels?", ORANGE),
             ("Missing", "There is no weight in this database.", RED)]
    for k, (head, body, colour) in enumerate(cards):
        x = 0.9 + k * 3.95
        s.card(x, 1.7, 3.65, 1.6, [head], 40, color=kit.WHITE, fill=colour, anchor="middle", align="center", bold=True)
        s.card(x, 3.5, 3.65, 2.4, [body], 24, anchor="middle", align="center")
    return s


def s_changes(n, story):
    s = kit.Slide("What changed since the proposal")
    stack(s, ["Three kinds of answer instead of four",
              "Fewer databases, but richer and better checked",
              "Tested on new topics and on a real database"], y=1.8, h=1.2, gap=0.3, size=28)
    return s


def s_eda(n, story):
    s = kit.Slide("Most of our questions can be answered")
    rows = common.load_jsonl(common.DATA)
    labels = [metrics.gold_fine(r) for r in rows]
    share = lambda *names: 100 * sum(x in names for x in labels) / len(labels)
    groups = [("Can answer", share("ANSWERABLE"), "047857"), ("Two meanings", share("AMBIGUOUS"), "B45309"),
              ("Something missing", share("UNDERSPECIFIED", "NOT_PRESENT"), "B91C1C")]
    for k, (name, value, colour) in enumerate(groups):
        y = 1.7 + k * 1.25
        s.text(0.9, y, 3.4, 0.9, name, 26, anchor="middle")
        s.card(4.4, y, 7.0 * value / 100, 0.9, [], fill=colour)
        s.text(4.5 + 7.0 * value / 100, y, 1.3, 0.9, f"{value:.0f}%", 28, bold=True, anchor="middle")
    banner(s, "So saying yes to everything looks good. Our score does not allow that.", 5.8)
    return s


def s_data(n, story):
    s = kit.Slide("How we made the practice examples")
    for k, text in enumerate(["A full description of a database", "We delete one thing",
                              "So we know the right answer"]):
        x = 0.9 + k * 4.1
        s.card(x, 2.2, 3.35, 2.4, [text], 28, anchor="middle", align="center")
        if k < 2:
            s.text(x + 3.35, 2.9, 0.75, 1.0, "→", 44, align="center", anchor="middle")
    banner(s, f"{n.data['databases']} databases and {n.data['items']:,} examples")
    return s


def s_compare(n, story):
    s = kit.Slide("What we compared")
    for x, head, body, colour in ((0.9, "Before", "A small model that we only ask nicely", GREY),
                                  (6.85, "After", "The same model, trained on our examples", BLUE_BAR)):
        s.card(x, 1.8, 5.6, 1.3, [head], 40, color=kit.WHITE, fill=colour, anchor="middle", align="center", bold=True)
        s.card(x, 3.3, 5.6, 2.2, [body], 28, anchor="middle", align="center")
    banner(s, "Both were tested on topics they never saw")
    return s


def s_result(n, story):
    s = kit.Slide("Training almost doubled the score")
    bars(s, [("Before training", score(n, n.ref), GREY), ("After training", score(n, "t1-seed1"), BLUE_BAR)])
    s.text(0.9, 6.45, 11.55, 0.5, "Score out of 100, on new topics", 18, align="center")
    return s


def s_wrong(n, story):
    s = kit.Slide("It is not perfect yet")
    accepted = score(n, "t1-seed1", column="false_sufficient")
    stack(s, [f"It still says yes to {accepted:.0f} of every 100 questions it cannot answer",
              "It sometimes misses that a question has two meanings",
              "It often changes its answer when the user pushes back"], y=1.8, h=1.2, gap=0.3, size=26)
    return s


def s_real(n, story):
    s = kit.Slide("On a real database: no clear win yet")
    bars(s, [("Best without training", score(n, "b3t-qwen15", "real"), GREY),
             ("After training", score(n, "t1-seed1", "real"), BLUE_BAR)])
    s.text(0.9, 6.45, 11.55, 0.5, "The two are close, and the test is small", 18, align="center")
    return s


def s_checks(n, story):
    s = kit.Slide("How we checked ourselves")
    stack(s, ["We removed examples that could still be answered",
              f"The question wording alone gives some hints (score {score(n, 'b1-question'):.0f})",
              "People label examples too: one of us is done, one is next"], y=1.8, h=1.2, gap=0.3, size=26)
    return s


def s_related(n, story):
    s = kit.Slide("What others did")
    rows = [["Idea", "Recent work"],
            ["Make hard questions by editing a database", "PRACTIQ (2025)"],
            ["Train a model to say no", "BAR-SQL, LatentRefusal (2026)"],
            ["Find questions with two meanings", "AIR, ABISS (2026)"],
            ["Test how models read database designs", "SchemaBridge (2026)"],
            ["Let models judge each other", "CoEval (2026)"]]
    s.table(0.9, 1.5, 11.55, rows, [6.6, 4.95], 22, row_h=0.68)
    banner(s, "We add: say what is missing, and test on new topics", 6.05)
    return s


def s_next(n, story):
    s = kit.Slide("The plan")
    rows = [["When", "What", "If it goes wrong"],
            ["13-19 Dec", "Human labels", "Fewer items"],
            ["20-26 Dec", "Better examples, a second model", "Keep today's examples"],
            ["27 Dec - 2 Jan", "Teach it to stand its ground", "Report the problem"],
            ["3-9 Jan", "More tests", "Only two test sets"],
            ["10-16 Jan", "Final presentation and repository", "-"]]
    s.table(0.9, 1.6, 11.55, rows, [2.7, 5.1, 3.75], 20, row_h=0.8)
    return s


def s_end(n, story):
    s = kit.Slide("In one sentence")
    s.card(0.9, 2.0, 11.55, 2.8, ["After training, a small model is much better at saying when a database cannot "
                                  "answer. It is not perfect yet."], 34, anchor="middle", align="center")
    s.text(0.9, 5.4, 11.55, 0.8, "Questions?", 36, align="center")
    return s


def s_details(n, story):
    s = kit.Slide("Details, for questions")
    s.text(0.9, 3.2, 11.55, 1.0, "The full tables and methods", 28, align="center")
    return s


SIMPLE = [s_cover, s_problem, s_answers, s_changes, s_related, s_data, s_eda, s_compare, s_result, s_wrong, s_real,
          s_checks, s_next, s_end]

BUILDERS = SIMPLE + [s_details, problem, changes, related, data_pipeline, eda, methods, results, errors, our_ideas,
                     real_and_humans, backup_rules, backup_prompt, backup_settings, backup_licences,
                     backup_full("test", "Backup: all methods, new domains", FULL_TEST),
                     backup_full("real", "Backup: all methods, real database", FULL_REAL)]


class Values(dict):
    """A value that is not there shows as "?" and is listed, so that no sentence quietly claims a number."""

    def __init__(self, *args):
        super().__init__(*args)
        self.unknown = set()

    def __missing__(self, key):
        self.unknown.add(key)
        return "?"


def fill(thing, values):
    if isinstance(thing, str):
        return thing.format_map(values)
    if isinstance(thing, list):
        return [fill(x, values) for x in thing]
    if isinstance(thing, dict):
        return {k: fill(x, values) for k, x in thing.items()}
    return thing


def load_story(n):
    """story.json with the numbers filled in."""
    values = Values(n.values())
    story = fill(read(STORY, {}), values)
    if values.unknown:
        print("no value yet for:", ", ".join(sorted(values.unknown)))
    return story


def build_slides(n, story):
    slides = [build(n, story) for build in BUILDERS]
    for number, slide in enumerate(slides, 1):
        slide.notes = " ".join([story.get("slides", {}).get(str(number), {}).get("notes", ""), slide.notes]).strip()
    return slides


def theme_background(work):
    """The proposal theme's background: a blue gradient under a lighting picture at 30% opacity."""
    with zipfile.ZipFile(PROPOSAL) as z:
        (work / "overlay.png").write_bytes(z.read("ppt/media/image2.png"))
    return "0097C4", "012354", work / "overlay.png", 0.3


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--browser", default=shutil.which("msedge") or shutil.which("chrome") or
                    "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe")
    ap.add_argument("--preview", help="also write one PNG per slide into this folder")
    args = ap.parse_args()

    n = Numbers()
    slides = build_slides(n, load_story(n))
    OUT.mkdir(parents=True, exist_ok=True)
    # the talk is the simple slides only; the detailed ones are a second file, for questions
    slides, details = slides[:len(SIMPLE)], slides[len(SIMPLE):]
    kit.write_pptx(slides, PROPOSAL, OUT / "interim.pptx")
    kit.write_pptx(details, PROPOSAL, OUT / "interim_details.pptx")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        work = Path(tmp)
        page = work / "deck.html"
        page.write_text(kit.to_html(slides, theme_background(work)), encoding="utf-8")
        if not Path(args.browser).exists():
            print(f"no browser at {args.browser}: the PDF was not written")
            return
        profile = work / "profile"
        dom = kit.browser(args.browser, profile, "--dump-dom", page.as_uri()).stdout
        start = dom.rfind('<pre id="check"')  # the last one: the script that writes it holds the same text
        problems = json.loads(html.unescape(dom[dom.index(">", start) + 1:dom.index("</pre>", start)])) \
            if start >= 0 else None
        print("layout check:", "not run" if problems is None else problems or "every box fits")
        pdf = OUT / "interim.pdf"
        result = kit.browser(args.browser, profile, "--no-pdf-header-footer", f"--print-to-pdf={pdf}", page.as_uri())
        if not pdf.exists():
            print(result.stderr[-800:])
        if args.preview:
            folder = Path(args.preview)
            folder.mkdir(parents=True, exist_ok=True)
            for k in range(len(slides)):
                single = work / f"slide{k}.html"
                single.write_text(kit.to_html(slides[k:k + 1], theme_background(work)), encoding="utf-8")
                kit.browser(args.browser, profile, f"--screenshot={folder / f'slide{k + 1:02d}.png'}",
                            "--window-size=1280,720", single.as_uri())
    print(f"{len(slides)} slides -> {common.rel(OUT / 'interim.pptx')}, {common.rel(OUT / 'interim.pdf')}")


if __name__ == "__main__":
    main()
