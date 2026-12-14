"""Draw from anonymous aggregate losses. Bundle in figures/reproduction/ with figure_style.py."""

from pathlib import Path
import sys

sys.dont_write_bytecode = True
import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator, FuncFormatter
import pandas as pd
import numpy as np

HERE = Path(__file__).resolve().parent
from figure_style import apply_style, VIRTUAL, SECONDARY, MUTED

apply_style()


def read(name):
    return pd.read_csv(HERE / "inputs" / ("selection_" + name + ".csv"))


def tick(x, _):
    if abs(x) < 1e-10:
        return "0"
    return ("−" if x < 0 else "") + f"{abs(x):.5f}".rstrip("0").rstrip(".")


def plot(out):
    b = read("blocks")
    c = read("contrasts")
    prev = read("editing")
    b = b.loc[b.complete == 1]
    fig = plt.figure(figsize=(7.0, 3.6))
    fig.text(0.013, 0.96, "A", fontweight="bold", fontsize=11)
    fig.text(0.058, 0.96, "Error reduction over a uniform draw", fontweight="bold", fontsize=10.5)
    marks = [
        Line2D([], [], color=VIRTUAL, lw=0, marker="o", markersize=5.4),
        Line2D([], [], color=MUTED, lw=0, mfc="white", marker="D", markersize=4.7),
    ]
    fig.legend(
        marks,
        ["Selected in advance", "Best in hindsight"],
        loc="center right",
        bbox_to_anchor=(1, 0.972),
        ncol=2,
        frameon=False,
        fontsize=9,
        columnspacing=1,
        handlelength=1.1,
        handletextpad=0.34,
    )
    fig.text(0.013, 0.344, "B", fontweight="bold", fontsize=11)
    fig.text(0.058, 0.344, "Average error reduction by comparison", fontsize=10.5, fontweight="bold")
    fig.text(0.986, 0.345, "Positive values favor the agent’s decision", ha="right", fontsize=8.7, color=MUTED)
    axs = []
    for j, (metric, title) in enumerate([("A", "Three or more markers (pp)"), ("B", "Adjusted slopes (standardized)")]):
        subset = b.loc[b.metric.eq(metric)].sort_values("block")
        ax = fig.add_axes([0.111 + 0.485 * j, 0.484, 0.386, 0.352])
        ax.set_title(title, fontsize=9.8, pad=5.5)
        y = subset.uniform - subset[metric]
        high = subset.uniform - subset.oracle
        x = subset.block + 1
        ax.axhline(0, color="#737373", lw=0.8, ls=(0, (3, 2)))
        ax.vlines(x, y, high, lw=1.3, color="#9b9b9b")
        ax.scatter(x, high, marker="D", s=33, fc="white", edgecolor=MUTED, lw=0.9, zorder=4, clip_on=False)
        ax.scatter(x, y, s=15, marker="o", ec=VIRTUAL, fc=VIRTUAL, lw=0.75, zorder=5)
        ax.set_xlim(0.45, 12.55)
        ax.set_xticks(np.arange(1, 13))
        ax.set_xlabel("Initial program", labelpad=1.8)
        ax.margins(y=0.14)
        ax.yaxis.set_major_locator(MaxNLocator(nbins=4, min_n_ticks=3))
        ax.yaxis.set_major_formatter(FuncFormatter(tick))
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="x", length=2, pad=2)
        ax.tick_params(axis="y", length=0, pad=3)
        ax.grid(axis="y", color="#e1e1e1", zorder=-5, linewidth=0.45)
        ax.set_axisbelow(True)
        labels = [
            "Selection vs. uniform draw",
            "Selection vs. retuned model",
            "Selection vs. equal priority",
            "Editing vs. equal priority",
        ]
        labels_y = np.array([3.0, 2.0, 1.0, 0.0])
        ax = fig.add_axes([0.323 + 0.351 * j, 0.094, 0.296, 0.222])
        rows = [
            c.loc[(c.metric == metric) & (c.contrast == z)].iloc[0]
            for z in ["matched_vs_uniform", "matched_vs_R", "matched_vs_G"]
        ]
        rows.append(prev.loc[(prev.metric == metric) & (prev.contrast == "free_vs_generic")].iloc[0])
        ax.axvline(0, color="#737373", ls=(0, (3, 2)), lw=0.8)
        for i, (line, pos) in enumerate(zip(rows, labels_y)):
            clr = VIRTUAL if i != 3 else SECONDARY
            ax.plot([line.lo, line.hi], [pos, pos], lw=1.45, solid_capstyle="round", color=clr)
            ax.scatter(line["mean"], pos, marker="s" if i == 3 else "o", s=23, fc=clr, ec=clr, lw=0.5, zorder=3)
        ax.margins(x=0.105)
        ax.xaxis.set_major_locator(MaxNLocator(nbins=3, min_n_ticks=3))
        ax.xaxis.set_major_formatter(FuncFormatter(tick))
        ax.set_ylim(-0.55, 3.55)
        ax.set_yticks(labels_y, labels if j == 0 else [""] * 4)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0, pad=5)
        ax.tick_params(axis="x", length=2, pad=2)
        ax.axhline(0.5, lw=0.45, color="#bbbbbb")
        axs.append(ax)
    fig.savefig(out / "selection.pdf", metadata={"CreationDate": None, "ModDate": None})
    fig.savefig(out / "selection.png", dpi=260)
    plt.close(fig)


if __name__ == "__main__":
    out = HERE.parent / "outputs"
    out.mkdir(exist_ok=True)
    plot(out)
