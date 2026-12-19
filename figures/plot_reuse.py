"""Plot the 2024 NHIS policy comparison using the verified aggregate replay."""

import json
from pathlib import Path

import matplotlib as mpl

mpl.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

from figure_style import apply_style, INK, VIRTUAL, SECONDARY

apply_style()
OUT = Path(__file__).resolve().parents[1] / "outputs"
if not (OUT / "reuse.json").is_file():
    raise SystemExit("Run python -B studies/reuse/replay.py first.")
data = json.loads((OUT / "reuse.json").read_bytes())
scores = data["NHIS"]["sample"]
cost = data["times"]
keys = ["direct", "reuse_first", "rule", "matched"]
labels = ["Separate designs", "One shared model", "Assigned families", "Select from three"]
fig = plt.figure(figsize=(9.55, 2.45))
for x, title in [(0.158, "A   Error by task"), (0.481, "B   Combined error"),
                 (0.766, "C   Time for both tasks")]:
    fig.text(x, 0.932, title, weight="bold", size=11, va="center")


def legend(x, marker, color, label):
    fig.add_artist(Line2D([x], [0.81], transform=fig.transFigure, marker=marker,
                          color=color, lw=0, ms=4.8))
    fig.text(x + 0.014, 0.81, label, fontsize=9.3, va="center")


legend(0.183, "o", VIRTUAL, "Pairs")
legend(0.305, "s", SECONDARY, "Counts")
legend(0.497, "o", "#8291A6", "Set")
legend(0.61, "D", INK, "Mean")
fig.text(0.868, 0.81, "Summed job time", ha="center", va="center", fontsize=9.3)


def axes(x, width, limits, ticks, unit):
    ax = fig.add_axes([x, 0.21, width, 0.53])
    ax.set_ylim(3.5, -0.5)
    ax.set_xlim(*limits)
    ax.set_yticks(range(4), labels if x < 0.2 else [""] * 4)
    ax.set_xticks(ticks)
    ax.set_xlabel(unit, fontsize=9, labelpad=2)
    ax.tick_params(axis="y", length=0, pad=5, labelsize=9.5)
    ax.tick_params(axis="x", length=2, pad=2, labelsize=9)
    for spine in ("left", "right", "top"):
        ax.spines[spine].set_visible(False)
    ax.grid(axis="x", color="#E6E9EF", lw=0.65)
    ax.set_axisbelow(True)
    return ax


a = axes(0.158, 0.275, (0.142, 0.605), [0.2, 0.3, 0.4, 0.5], "MAE (pp)")
b = axes(0.481, 0.20, (0.23, 0.59), [0.3, 0.4, 0.5], "MAE (pp)")
c = axes(0.766, 0.216, (0, 376), [0, 100, 200, 300], "Seconds")
for j, key in enumerate(keys):
    pairs, counts, avg = scores["mean"][key][:3]
    a.plot([pairs, counts], [j, j], lw=1.1, color="#7A8593", zorder=1)
    for x, dx, marker, color, align in [(pairs, -0.017, "o", VIRTUAL, "right"),
                                        (counts, 0.017, "s", SECONDARY, "left")]:
        a.plot(x, j, marker=marker, color=color, ms=4.8, zorder=3)
        a.text(x + dx, j, f"{x:.3f}", va="center", ha=align, color=color, size=9, weight="bold")
    values = [v[key][2] for v in scores["panels"]]
    b.hlines(j, min(values), max(values), lw=0.75, color="#A6AEBD")
    b.scatter(values, j + np.array([-0.2, 0.2, -0.1, 0.1, -0.2, 0.2]),
              color="#8290A4", s=17, lw=0.5, edgecolors="white")
    b.plot(avg, j, marker="D", color=INK, ms=4.8)
    b.text(1.025, j, f"{avg:.3f}", transform=b.get_yaxis_transform(), va="center",
           ha="left", size=9.1, weight="bold")
    seconds = cost["mean"][key][0]
    c.barh(j, seconds, height=0.40, color=VIRTUAL)
    c.text(seconds + 8, j, f"{seconds:.1f}", size=9.1, va="center", weight="bold")
fig.savefig(OUT / "reuse.pdf", metadata={"CreationDate": None, "ModDate": None})
fig.savefig(OUT / "reuse.png", dpi=185)
plt.close(fig)
