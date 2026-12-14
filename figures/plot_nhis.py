"""Render the paired controls and the cost overlap diagnostic from aggregate numbers only."""

from pathlib import Path
import json
import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
from figure_style import apply_style, INK, VIRTUAL, SECONDARY, FIGURE_WIDTH

apply_style()
here = Path(__file__).resolve().parent
data = json.loads((here.parent / "studies" / "nhis" / "data" / "nhis_summary.json").read_text(encoding="utf8"))
fig = plt.figure(figsize=(FIGURE_WIDTH * 1.14, 2.10))
ax = fig.add_axes((0, 0, 1, 1))
ax.set_xlim(0, 504)
ax.set_ylim(144, 0)
ax.axis("off")
texts = []


def txt(x, y, v, size=8.7, b=False, h="left", col=INK):
    texts.append(ax.text(x, y, v, va="center", ha=h, fontsize=size, fontweight="bold" if b else "normal", color=col))


def line(x, y, X, Y, c="#bbbbbb", lw=0.55):
    ax.plot([x, X], [y, Y], color=c, lw=lw, zorder=1, solid_capstyle="butt")


def dot(x, y, c, marker):
    ax.scatter(x, y, s=19, marker=marker, c=c, linewidths=0.45, edgecolors="white", zorder=4)


def frame(x0, x1, y0, xmax, step):
    for x in range(0, xmax + 1, step):
        u = x0 + (x1 - x0) * x / xmax
        line(u, 36, u, y0, "#e2e2e2")
        line(u, y0, u, y0 + 2.4, "#828282")
        txt(u, y0 + 8, str(x), 8.2, h="center")
    line(x0, y0, x1, y0, "#848484")
    return lambda x: x0 + (x1 - x0) * x / xmax


txt(2, 8, "A", 11, True)
txt(16, 8, "Error by medical analysis", 10.6, True)
txt(263, 8, "B", 11, True)
txt(277, 8, "Overlap of the two cost barriers", 10.6, True)
line(254, 2, 254, 142, "#999999")
for x, y1, y2, lab in [(3, 109, 182, "Matched control"), (264, 363, 423, "Measured 2023")]:
    ref = INK if x == 3 else SECONDARY
    dot(x + 4, 25, ref, "s")
    txt(x + 11, 25, lab, 8.6)
    dot(y1, 25, VIRTUAL, "o")
    txt(y1 + 7, 25, "Agent model", 8.6)
txt(241, 25, "Closer", 8.7, True, h="right")
map1 = frame(99, 203, 114, 8, 2)
map2 = frame(357, 477, 114, 14, 2)
entries = [("A", "≥2 conditions"), ("B", "Cost barrier | ≥2"), ("C", "≥3 conditions"), ("D", "Admission | ≥2")]
for i, (k, label) in enumerate(entries):
    y = [44, 62, 88, 106][i]
    d = data["loss"][k]
    txt(3, y, label, 8.9)
    x1, x2 = [map1(d[key]) for key in ("control", "agent")]
    line(x1, y, x2, y, "#858585", 1.35)
    dot(x1, y, INK, "s")
    dot(x2, y, VIRTUAL, "o")
    txt(241, y, str(d["wins"]) + "/12", 9, True, "right")
line(3, 75, 245, 75, "#9f9f9f")
txt(151, 136, "Mean absolute error (pp)", 8.8, True, "center")
for i, (k, label) in enumerate(
    [
        ("sum", "Sum of item rates"),
        ("both", "Both barriers"),
        ("union", "Either barrier"),
        ("conditional", "Either barrier | ≥2"),
    ]
):
    y = [44, 62, 80, 106][i]
    txt(264, y, label, 8.9)
    x1, x2 = [map2(data[who][k]) for who in ("measured", "agent")]
    line(x1, y, x2, y, "#858585", 1.3)
    dot(x1, y, SECONDARY, "s")
    dot(x2, y, VIRTUAL, "o")
    if k in ("both", "conditional"):
        for x, v, col in [(x1, data["measured"][k], SECONDARY), (x2, data["agent"][k], VIRTUAL)]:
            txt(
                x + (-4.8 if x == min(x1, x2) else 4.8),
                y,
                f"{v:.2f}",
                8.35,
                True,
                "right" if x == min(x1, x2) else "left",
                col,
            )
line(264, 93, 502, 93, "#9f9f9f")
txt(425, 136, "Mean across groups (%)", 8.8, True, "center")
fig.canvas.draw()
bounds = [t.get_window_extent() for t in texts]
for i, b in enumerate(bounds):
    assert b.x0 >= 0 and b.x1 <= fig.bbox.width and b.y0 >= 0 and b.y1 <= fig.bbox.height, texts[i].get_text()
    for j in range(i):
        if b.overlaps(bounds[j]):
            print("check spacing", texts[j].get_text(), texts[i].get_text())
out = here.parent / "outputs"
out.mkdir(exist_ok=True)
fig.savefig(out / "nhis.png", dpi=260)
fig.savefig(out / "nhis.pdf", metadata={"CreationDate": None, "ModDate": None})
plt.close(fig)
