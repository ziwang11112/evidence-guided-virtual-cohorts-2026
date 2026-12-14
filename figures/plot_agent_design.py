"""Draw the draft 3 example from aggregate errors and model parameters.

From this folder, run python -B plot_agent_design.py.
The paired JSON contains all values. No source rows, model calls or RNG needed.
"""

import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

HERE = Path(__file__).resolve().parent
from figure_style import apply_style, INK, VIRTUAL, SECONDARY, MUTED, RULE, FIGURE_WIDTH

apply_style()
W, H = FIGURE_WIDTH * 72 / 3, 168
HAIR, TRACK = "#b6b6b6", "#d4d4d4"
DATA = json.loads((HERE / "inputs" / "agent_design.json").read_bytes())


def label(ax, x, y, s, size=9, c=INK, bold=False, align="center", italic=False):
    return ax.text(
        x,
        y,
        s,
        va="center",
        ha=align,
        size=size,
        color=c,
        weight="bold" if bold else "normal",
        style="italic" if italic else "normal",
    )


def stroke(ax, x0, y0, x1, y1, c=RULE, w=0.8, style="-"):
    ax.plot((x0, x1), (y0, y1), color=c, lw=w, ls=style, solid_capstyle="butt")


def arrow(ax, x0, y0, x1, y1, c=VIRTUAL, lw=1.0, zorder=1):
    ax.add_patch(
        FancyArrowPatch(
            (x0, y0),
            (x1, y1),
            arrowstyle="-|>",
            color=c,
            shrinkA=0,
            shrinkB=0,
            mutation_scale=6.6,
            lw=lw,
            zorder=zorder,
        )
    )


def factors(ax):
    label(ax, 84, 25, "Increase both BMI loadings")
    label(ax, 84, 42, "Assigned BMI", 9.4, VIRTUAL, True)
    a, b = DATA["bmi_loadings"]
    label(ax, 84, 55, f"{a:.2f} → {b:.2f}", 9.4, VIRTUAL, True)
    for left, x in ((True, 38), (False, 130)):
        start = 51 if left else 117
        stroke(ax, start, 42, x, 42, VIRTUAL, 1)
        arrow(ax, x, 42, x, 70)
        label(ax, x, 77, "Glycemic score" if left else "Lipid score", 9.1)
        arrow(ax, x, 84, x, 99, MUTED, 0.85)
        label(ax, x, 106, "HbA1c rank" if left else "HDL rank", 9.1)
    arrow(ax, 70, 77, 104, 77, MUTED, 0.85)
    label(ax, 87, 70, f"{DATA['glycemia_to_lipid']:.2f}", 8.4, MUTED)


def mixture(ax):
    label(ax, 84, 25, "Draw one profile per adult")
    label(ax, 11, 43, "Profile", 8.5, MUTED, True, "left")
    label(ax, 88, 43, "Shared loading", 8.5, MUTED, True)
    label(ax, 149, 43, "df", 8.5, MUTED, True)
    for i, (name, params) in enumerate(DATA["profiles"].items()):
        y = 58 + i * 15
        value = params["loading"]
        label(ax, 11, y, name, 8.9, align="left")
        stroke(ax, 60, y, 107, y, TRACK, 1.1)
        x = 60 + 47 * value
        stroke(ax, 60, y, x, y, VIRTUAL, 1.25)
        ax.plot(x, y, "o", ms=4.5, mfc=VIRTUAL, mec=VIRTUAL, mew=0.5)
        label(ax, 126, y, f"{value:.2f}", 8.9, VIRTUAL, True, "right")
        label(ax, 149, y, str(params["df"]), 8.9)
    label(ax, 84, 106, "Rank scores across profiles", 9.1)


def swaps(ax):
    label(ax, 84, 25, f"Propose swaps over {DATA['sweeps']} sweeps")
    label(ax, 34, 42, "Current", 8.6, MUTED, True)
    label(ax, 134, 42, "Proposed", 8.6, MUTED, True)
    for y, first in ((58, True), (76, False)):
        x = 34
        label(ax, x, y, "HDL rank i" if first else "HDL rank j", 9.1, VIRTUAL if first else MUTED, True)
        label(ax, W - x, y, "HDL rank j" if first else "HDL rank i", 9.1, MUTED if first else VIRTUAL, True)
    arrow(ax, 59, 76, 109, 58, MUTED)
    stroke(ax, 59, 58, 109, 76, "white", 3.6)
    arrow(ax, 59, 58, 109, 76, VIRTUAL, 1.2, zorder=3)
    label(ax, 84, 96, "BMI × smoking and BMI × recreation", 8.7)
    label(ax, 84, 107, f"enter the swap rule for {DATA['outcomes']} outcomes", 8.7)


def losses(ax, model):
    """Horizontal strips use distinct endpoint scales, fixed across programs."""
    stroke(ax, 8, 120, 160, 120, HAIR, 0.65)
    mae = DATA["mae"]
    for metric, y, title, upper, color, digits in (
        ("A", 134, "Clustering MAE (pp)", 3, VIRTUAL, 2),
        ("B", 155, "Slope MAE", 0.1, SECONDARY, 4),
    ):
        value = mae[model][metric]
        best = value == min(rec[metric] for rec in mae.values())
        label(ax, 8, y, title, 8.65, align="left")
        start, end = 87, 128
        stroke(ax, start, y, end, y, TRACK, 1.25)
        stroke(ax, start, y, start + (end - start) * value / upper, y, color, 3.5)
        label(ax, 160, y, f"{value:.{digits}f}", 9.8, color, best, "right")


def draw(out):
    fig = plt.figure(figsize=(FIGURE_WIDTH * 1.22, H / 72))
    for i, (model, name, panel) in enumerate(
        (
            ("R", "Retuned factors", factors),
            ("X", "Latent profile mixture", mixture),
            ("Y", "Metropolis swaps", swaps),
        )
    ):
        ax = fig.add_axes([i / 3, 0, 1 / 3, 1])
        ax.set(xlim=(0, W), ylim=(H, 0))
        ax.axis("off")
        if i:
            stroke(ax, 0, 4, 0, H - 5, HAIR, 0.6)
        label(ax, 8, 9, "ABC"[i], 11, bold=True, align="left")
        label(ax, 26, 9, name, 10.6, bold=True, align="left")
        panel(ax)
        losses(ax, model)
    fig.savefig(out / "agent_design.pdf", metadata={"CreationDate": None, "ModDate": None})
    fig.savefig(out / "agent_design.png", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    out = HERE.parent / "outputs"
    out.mkdir(exist_ok=True)
    draw(out)
