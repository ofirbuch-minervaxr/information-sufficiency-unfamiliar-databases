"""The two required drawings (build plan Step 19): Visuals/visual_abstract.png and Visuals/pipeline.png.

Every number and the worked example are read from files: Data/processed/suff_v1_report.json, Results/summary.csv,
Results/criteria.json, Data/real/real_v1.jsonl. A number whose file does not exist yet is left out.
Usage (from the repository root):  python Code/evaluation/diagrams.py
"""
import csv
import sys
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "utils"))
import common  # noqa: E402
import plot_style  # noqa: E402

plt = plot_style.setup()
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

VISUALS = common.ROOT / "Visuals"
EXAMPLE = "student_club:b06:drop_col"
BLUE, ORANGE, GREEN, YELLOW = plot_style.SERIES[:4]
NEUTRAL = "#f5f5f5"


def box(ax, x, y, w, h, title, body=(), edge=plot_style.AXIS, fill=NEUTRAL, title_size=11.5, body_size=9.5, wrap=None):
    """A rounded box with a bold title and wrapped body lines; (x, y) is the lower left corner, in 0..100 units."""
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2", linewidth=1.6,
                                edgecolor=edge, facecolor=fill, mutation_aspect=1.0))
    ax.text(x + 1.2, y + h - 1.6, title, fontsize=title_size, fontweight="bold", va="top", color=plot_style.INK)
    width = wrap or int(w * 1.55)
    lines = []
    for item in body:
        lines += textwrap.wrap(item, width) or [""]
    ax.text(x + 1.2, y + h - 6.2, "\n".join(lines), fontsize=body_size, va="top", color=plot_style.INK,
            linespacing=1.35)


def arrow(ax, start, end):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=16, linewidth=1.8,
                                 color=plot_style.MUTED, shrinkA=0, shrinkB=0))


def canvas(width, height):
    fig, ax = plt.subplots(figsize=(width, height))
    ax.set_xlim(-0.4, 100.4)
    ax.set_ylim(0, 100)
    ax.axis("off")
    return fig, ax


def save(fig, name):
    VISUALS.mkdir(parents=True, exist_ok=True)
    fig.savefig(VISUALS / f"{name}.png", dpi=170)
    plt.close(fig)


def example():
    """(question, the removed item, the verdict line) of the worked example, from the real database."""
    row = next(r for r in common.load_jsonl(common.REAL) if r["id"] == EXAMPLE)
    reason = f" ({row['reason']})" if row["reason"] else ""
    return row["question"], row["removed"]["target"], f"{row['label']}{reason}: {row['missing_text']}"


def headline():
    """One result sentence from Results, or None while the runs do not exist."""
    summary, criteria = common.ROOT / "Results" / "summary.csv", common.ROOT / "Results" / "criteria.json"
    if not (summary.exists() and criteria.exists()):
        return None
    reference = common.read_json(criteria).get("reference")
    with open(summary, encoding="utf-8", newline="") as f:
        rows = {r["method"]: r for r in csv.DictReader(f) if r["set"] == "test"}
    ours = rows.get("t1-seed1")
    if not (ours and reference in rows):
        return None
    base = rows[reference]
    return (f"On databases and domains never seen in training: macro-F1 {100 * float(ours['macro3']):.0f}% for our "
            f"judge against {100 * float(base['macro3']):.0f}% for the best untrained prompt of the same model; "
            f"unanswerable questions accepted: {100 * float(ours['false_sufficient']):.0f}% against "
            f"{100 * float(base['false_sufficient']):.0f}%.")


def visual_abstract():
    question, removed, verdict = example()
    fig, ax = canvas(13.5, 8.2)
    ax.text(0, 99, "Check first, then answer: can this database answer this question?", fontsize=17,
            fontweight="bold", va="top")
    box(ax, 0, 52, 29, 38, "Input", [
        "A business question, and what is known about the database:",
        "• tables and columns", "• one-line column notes", "• foreign keys and 3 sample rows",
        "• business terms", "", f"Example: “{question}”", f"({removed} is not stored)"], wrap=44)
    box(ax, 36, 58, 27, 26, "The judge", [
        "Qwen2.5-1.5B-Instruct with a LoRA adapter that we train.",
        "It runs before any SQL is written and returns one short verdict with what is missing."],
        edge=BLUE, wrap=40)
    arrow(ax, (29.8, 71), (35.2, 71))
    outcomes = [(79, BLUE, "ANSWERABLE", "Go on: write the SQL."),
                (66, ORANGE, "AMBIGUOUS", "Ask which of the two meanings."),
                (49.5, YELLOW, "NOT ANSWERABLE", "Underspecified: ask for the missing note. "
                                                 "Not present: say what is not stored.")]
    for y, colour, title, text in outcomes:
        h = 14.5 if title == "NOT ANSWERABLE" else 11
        box(ax, 70, y, 30, h, title, [text], edge=colour, wrap=46)
        arrow(ax, (63.8, 71), (69.4, y + h / 2))
    ax.text(70, 47.5, textwrap.fill(f"On the example: {verdict}", 52), fontsize=9, va="top", color=plot_style.MUTED)

    ax.text(0, 39, "Where the labels come from: we remove one thing, so we know what is missing", fontsize=12.5,
            fontweight="bold", va="top")
    found = counts()
    how_many = f"{found[1]} invented" if found else "Invented"
    box(ax, 0, 13, 29, 21, "1. A complete database", [
        f"{how_many} business databases with questions and the SQL that answers each one.",
        "Label: ANSWERABLE."], wrap=44)
    box(ax, 35.5, 13, 29, 21, "2. Remove one thing", [
        "Drop a column the SQL needs (NOT PRESENT), or the note that explains its codes (UNDERSPECIFIED)."],
        edge=ORANGE, wrap=44)
    box(ax, 71, 13, 29, 21, "3. Paired control", [
        "The same reduced database with a question that does not need the removed thing stays ANSWERABLE, so "
        "“something looks missing” is not enough."], edge=GREEN, wrap=44)
    arrow(ax, (29.8, 23.5), (34.8, 23.5))
    arrow(ax, (65.3, 23.5), (70.3, 23.5))
    use = "Use: a guard in front of a text-to-SQL assistant, so that it asks or says no instead of inventing a number."
    ax.text(0, 8, use, fontsize=11.5, va="top")
    result = headline()
    if result:
        ax.text(0, 3.5, textwrap.fill(result, 130), fontsize=11, va="top", color=BLUE, fontweight="bold")
    save(fig, "visual_abstract")


def counts():
    path = common.DATA.with_name(common.DATA.stem + "_report.json")
    if not path.exists():
        return None
    report = common.read_json(path)
    by_split = {s: sum(v.values()) for s, v in report["counts"].items()}
    return report["items"], report["databases"], by_split, report.get("removed_by_necessity_check", 0)


def pipeline():
    found = counts()
    items, databases, by_split, removed = found if found else (None, None, {}, None)
    split_text = [f"{s}: {by_split[s]} items" for s in ("train", "val", "test") if s in by_split]
    fig, ax = canvas(13.5, 6)
    ax.text(0, 99, "From database descriptions to a measured judge", fontsize=16, fontweight="bold", va="top")
    top = [("Database specs", ["Written by Claude sub-agents (Opus, Sonnet, Haiku): tables, rows, column notes, "
                               "questions with SQL, ambiguous questions."]),
           ("Validator", ["Every SQL runs; the two readings of an ambiguous question give different results; needed "
                          "notes are listed."]),
           ("Builder", ["Eleven variants: remove a column or a note, add a resolving note, paired controls."]),
           ("Checks", ["Code checks every item. On validation and test a solver agent confirms that removed items "
                       "really block the answer."] + ([f"Items dropped: {removed}."] if removed is not None else []))]
    for k, (title, body) in enumerate(top):
        box(ax, k * 25.5, 56, 22.5, 32, title, body, wrap=33)
        if k:
            arrow(ax, (k * 25.5 - 2.6, 72), (k * 25.5 - 0.4, 72))
    size = [f"{items} items from {databases} databases."] if items else []
    bottom = [("Evaluation", ["Label scoring and generation; macro-F1, false-sufficient rate, pair accuracy; "
                              "baselines, panel of three, pressure test; one real database."], GREEN),
              ("Training", ["LoRA on Qwen2.5-1.5B-Instruct, on the local GPU. Fixed settings; the last epoch is reported."], BLUE),
              ("Splits by domain", size + split_text + ["Test domains are never seen in training."], ORANGE)]
    for k, (title, body, colour) in enumerate(bottom):
        box(ax, k * 34.25, 12, 31.5, 28, title, body, edge=colour, wrap=47)
    arrow(ax, (87.75, 55.4), (87.75, 40.6))
    arrow(ax, (68, 26), (66.1, 26))
    arrow(ax, (33.75, 26), (31.85, 26))
    save(fig, "pipeline")


def main():
    visual_abstract()
    pipeline()
    print("Visuals/visual_abstract.png, Visuals/pipeline.png")


if __name__ == "__main__":
    main()
