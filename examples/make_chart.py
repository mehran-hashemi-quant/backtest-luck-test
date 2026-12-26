"""Draws images/best_of_200.png from the two example searches."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lucktest import search_test  # noqa: E402
from lucktest.cli import read_daily  # noqa: E402

INK, MUTED, GRID, OTHERS, BEST = "#1a1a19", "#6b6a64", "#e8e6df", "#c9c7bf", "#2a62c9"


def main():
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK,
                         "axes.edgecolor": GRID, "xtick.color": MUTED, "ytick.color": MUTED,
                         "axes.labelcolor": MUTED})
    fig, axes = plt.subplots(2, 2, figsize=(11, 6.6), height_ratios=[1.7, 1], sharex="row", sharey="row")
    cases = (("No variant has an edge", "search_no_edge.csv"), ("One variant has a real edge", "search_real_edge.csv"))
    for col, (title, file) in enumerate(cases):
        _, x = read_daily(ROOT / "examples" / file)
        res, curves = search_test(x), x.cumsum(axis=0)
        ax = axes[0, col]
        ax.plot(curves, color=OTHERS, lw=0.5, alpha=0.6)
        ax.plot(curves[:, res.best], color=BEST, lw=2.4)
        ax.annotate(f"best of 200\n{curves[-1, res.best]:+.0f} R", (len(x) - 1, curves[-1, res.best]),
                    xytext=(-8, 8), textcoords="offset points", ha="right", va="bottom", color=INK, weight="bold")
        ax.set_title(title, loc="left", weight="bold", fontsize=13, pad=10)
        ax.set_xlabel("trading day")
        ax = axes[1, col]
        ax.hist(res.luck_t, bins=30, color=OTHERS, edgecolor="white", linewidth=0.8)
        ax.axvline(res.t_best, color=BEST, lw=2.4)
        said = "luck does this well in 1 of 1,000 worlds or fewer" if res.p_search <= 0.0011 else \
            f"luck does this well in {res.p_search:.0%} of worlds"
        ax.set_title(said, loc="left", fontsize=11, pad=8)
        ax.set_xlabel("best t score: luck (grey), found (blue)")
        ax.set_yticks([])
    axes[0, 0].set_ylabel("running total, R")
    axes[0, 0].set_ylim(None, 122)
    for ax in axes.flat:
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(length=0)
    for ax in axes[0]:
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
    fig.tight_layout(h_pad=2, w_pad=3)
    fig.savefig(ROOT / "images" / "best_of_200.png", dpi=150, facecolor="white")


if __name__ == "__main__":
    main()
