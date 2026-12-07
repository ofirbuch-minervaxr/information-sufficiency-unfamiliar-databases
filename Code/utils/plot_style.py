"""One look for every figure: a colour-blind-checked reference palette, thin marks, a hairline grid.

Colour follows the thing it names in every figure: a label, a split, an author model or a method keeps its colour.
Figures are written to Visuals/result_figures/.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
FIGURES = ROOT / "Visuals" / "result_figures"

INK, MUTED, GRID, AXIS, SURFACE = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#ffffff"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
LABELS = {"ANSWERABLE": SERIES[0], "AMBIGUOUS": SERIES[1], "UNDERSPECIFIED": SERIES[2], "NOT_PRESENT": SERIES[3]}
BLUES = ["#ffffff", "#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]


def setup():
    plt.rcParams.update({
        "font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 10, "text.color": INK,
        "axes.edgecolor": AXIS, "axes.labelcolor": MUTED, "axes.titlesize": 11, "axes.titlelocation": "left",
        "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "axes.axisbelow": True,
        "grid.color": GRID, "grid.linewidth": 0.8, "xtick.color": MUTED, "ytick.color": MUTED,
        "xtick.labelcolor": MUTED, "ytick.labelcolor": MUTED, "legend.frameon": False,
        "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.dpi": 160, "savefig.bbox": "tight"})
    return plt


def save(fig, name):
    FIGURES.mkdir(parents=True, exist_ok=True)
    path = FIGURES / f"{name}.png"
    fig.savefig(path)
    plt.close(fig)
    return path


def ink_on(colour):
    """Text placed inside a filled segment: near-black on yellow, white otherwise."""
    return "#0b0b0b" if colour == SERIES[3] else "#ffffff"


def stacked_shares(ax, groups, shares, keys, colours, min_label=0.07):
    """Horizontal 100% bars, one per group; shares[group][key] is a fraction. A segment too thin has no number."""
    for y, group in enumerate(groups):
        left = 0.0
        for key in keys:
            value = shares[group].get(key, 0.0)
            ax.barh(y, value, left=left, height=0.62, color=colours[key], edgecolor=SURFACE, linewidth=1.5)
            if value >= min_label:
                ax.text(left + value / 2, y, f"{value:.0%}", ha="center", va="center", fontsize=8,
                        color=ink_on(colours[key]))
            left += value
    ax.set_yticks(range(len(groups)), groups)
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    ax.grid(False)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
