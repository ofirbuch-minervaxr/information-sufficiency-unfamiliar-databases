"""The charts of the new system, drawn from the stored result files.

Usage (from the repository root):
  python Code/top3/figures.py --set test
Writes Visuals/result_figures/top3_main.png and top3_failures.png.
"""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import core  # noqa: E402
import common  # noqa: E402

OUT = common.ROOT / "Visuals" / "result_figures"
INK, SOFT, GRID = "#191919", "#5f5f5f", "#e4e4e4"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"   # a set checked for colour-blind readers
SYSTEMS = [("existing: one answer", "Existing model, one answer", AQUA),
           ("several", "Existing model, up to three answers", ORANGE),      # its best prompt: "several_answers" in the results
           ("new system", "New system, up to three answers", BLUE)]


def start(width, height):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 15, "text.color": INK,
                         "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": INK, "figure.dpi": 200})
    return plt, plt.figure(figsize=(width, height), facecolor="white")


def clean(ax, limit=100):
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(length=0)
    ax.set_xlim(0, limit)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def main_chart(m, path):
    """Share of questions for which the user sees what they meant."""
    s, n = m["strict"], m["strict"]["new system"]["n"]
    groups = [("clear", "found", f"Clear questions ({n['clear']}):\nthe right answer is shown"),
              ("settled", "found", f"A note settles the meaning ({n['settled']}):\nthe right answer is shown"),
              ("two_meanings", "found", f"Two meanings ({n['two_meanings']}):\nthe user's meaning is shown"),
              ("two_meanings", "all_found", f"Two meanings ({n['two_meanings']}):\nboth are shown")]
    plt, fig = start(12.5, 5.6)
    ax = fig.add_subplot()
    for g, (kind, field, _) in enumerate(groups):
        for k, (name, _, colour) in enumerate(SYSTEMS):
            value, y = s[m["several_answers"] if name == "several" else name][kind][field], g + (k - 1) * 0.27
            ax.barh(y, value, height=0.24, color=colour)
            ax.text(value + 0.8, y, f"{value:.0f}%", va="center", fontsize=13)
    ax.set_yticks(range(len(groups)), [t for *_, t in groups])
    ax.invert_yaxis()
    clean(ax)
    ax.set_xticks(range(0, 101, 20), [f"{v}%" for v in range(0, 101, 20)])
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for *_, c in SYSTEMS]
    fig.legend(handles, [t for _, t, _ in SYSTEMS], loc="upper center", ncol=3, frameon=False, fontsize=13, handlelength=1)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(path)
    plt.close(fig)


def failures_chart(counts, path):
    """Why the existing model does not give the full answer."""
    names = {"one_of_two_meanings": "Two meanings, only one shown", "added_condition": "Adds a condition nobody asked for",
             "wrong_logic": "Wrong condition, code or calculation", "wrong_column": "Wrong table or column",
             "did_not_run": "The query does not run", "ignored_the_note": "Ignores a note in the description", "gold_error": "Our stored answer is arguable"}
    rows = sorted(((r["all"], names[t]) for t, r in counts["types"].items() if r["all"]), reverse=True)
    plt, fig = start(10, 0.75 * len(rows) + 0.9)
    ax = fig.add_subplot()
    for y, (value, _) in enumerate(rows):
        ax.barh(y, value, height=0.5, color=BLUE)
        ax.text(value + max(v for v, _ in rows) * 0.012, y, str(value), va="center")
    ax.set_yticks(range(len(rows)), [t for _, t in rows])
    ax.invert_yaxis()
    clean(ax, max(v for v, _ in rows) * 1.08)
    ax.set_xticks([])
    ax.xaxis.grid(False)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--set", default="test")
    ap.add_argument("--out", default=str(OUT))
    args = ap.parse_args()
    folder, out = core.RESULTS / args.set, Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    main_chart(common.read_json(folder / "metrics.json"), out / "top3_main.png")
    failures_chart(common.read_json(folder / "failures_counts.json"), out / "top3_failures.png")
    print("wrote the charts to", out)


if __name__ == "__main__":
    main()
