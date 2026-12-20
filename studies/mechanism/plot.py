"""Draw Figure 3 from aggregate scores using portable typography."""
import csv
from pathlib import Path
from statistics import fmean
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "figures"))
from figure_style import apply_style, FIGURE_WIDTH, VIRTUAL

SURVEYS = ("BRFSS", "NSCH", "NHIS", "HINTS")
BLUE = ("o", VIRTUAL)
GRAY = ("s", "#4D5B6D")
PLUM = ("^", "#79388B")
GRID, RULE, JOIN = "#D5DEE8", "#B9C6D6", "#8296AE"


def rows(filename, arms=None):
    """Verify one result per expected survey, block and arm."""
    with (HERE / filename).open(encoding="utf-8-sig", newline="") as f:
        table = list(csv.DictReader(f))
    expected = {(s, b, a) for s in SURVEYS for b in range(1, 7) for a in (arms or [""])}
    actual = {(r["study"], int(r["block"]), r.get("arm", "")) for r in table}
    if actual != expected or len(table) != len(expected):
        raise ValueError(f"Incomplete or duplicate results in {filename}")
    return table


def means(table, *columns):
    """Compute equally weighted survey means of the selected MAEs in pp."""
    return [
        [fmean(float(r[col]) for r in table if r["study"] == s) for col in columns]
        for s in SURVEYS
    ]


def scores():
    # A. Three separately elicited conditions in the follow-up, sampled MAEs.
    sampled = rows("matched.csv")
    a = means(sampled, "pair_C", "pair_I", "pair_S")
    # B. Correct descriptions only, exact MAEs before and after permuting
    # the same interactions and restoring each age group's six item rates.
    placement = rows("placement_blocks.csv")
    b = means(placement, "C", "C_wrong")
    # C. Same programs and permutations as B, also matching the original
    # probability of each count. The baseline is the agent model in both.
    counts = rows("law_check_blocks.csv")
    lookup = {(u["study"], u["block"]): u for u in placement}
    for v in counts:
        u = lookup[v["study"], v["block"]]
        if (abs(float(v["C"]) - float(u["C"])) > 1e-8 or
                abs(float(v["C_margins"]) - float(u["C_wrong"])) > 1e-8):
            raise ValueError("Mismatch across the two fits")
    c = means(counts, "C", "C_counts")
    return a, b, c


def main():
    apply_style()
    data = scores()
    titles = ("Label permutation", "Interaction permutation", "Fixed count distribution")
    keys = ([(BLUE, "Original"), (GRAY, "Item IDs (A only)"), (PLUM, "Reassigned")],
            [(BLUE, "Original"), (PLUM, "Reassigned")],
            [(BLUE, "Original"), (PLUM, "Reassigned")])
    fig = plt.figure(figsize=(FIGURE_WIDTH, 1.86))
    marks = [Line2D([], [], linestyle="none", color=color, marker=shape,
                    markersize=5.7, markeredgewidth=0, label=label)
             for (shape, color), label in keys[0]]
    fig.legend(handles=marks, loc="center", bbox_to_anchor=(.50,.948), ncol=3,
               handlelength=.82, handletextpad=.37, columnspacing=2.0,
               borderpad=0, frameon=False, fontsize=9.0)
    fig.text(.514,.053,"Mean absolute error in pair prevalence (percentage points)",
             ha="center", va="center", fontsize=9.15)
    for i, (left, width) in enumerate(((.074, .219), (.383, .219), (.692, .219))):
        ax = fig.add_axes((left, .216, width, .567))
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.set_ylim(3.5, -.5)
        ax.set_yticks(range(4), SURVEYS if i == 0 else [""] * 4)
        ax.get_yticklabels()[-1].set_weight("bold")
        ax.tick_params(length=0, labelsize=8.65, pad=3.5)
        ax.axhspan(2.5, 3.5, color="#F1F4FA", zorder=-2)
        ax.set_axisbelow(True)
        ax.grid(axis="x", lw=.47, color=GRID)
        for y in (.5, 1.5, 2.5):
            ax.axhline(y, color=RULE, lw=.45)
        ax.set_xticks([0, .3, .6, .9, 1.2], ["0", "0.3", "0.6", "0.9", "1.2"])
        ax.set_xlim(-.045, 1.245)
        fig.text(left - .004, .841, "ABC"[i] + "   " + titles[i], fontsize=9.65,
                 weight="bold", ha="left", va="center")
        ax.text(1.183, 1.102, "Δ", va="center", weight="bold", fontsize=9.5,
                ha="center", transform=ax.transAxes)
        for row, values in enumerate(data[i]):
            ys = [row] * len(values)
            ax.plot(values, ys, lw=1.1, color=JOIN, zorder=2)
            for ((marker, color), _), x, y in zip(keys[i], values, ys):
                ax.plot(x, y, marker=marker, color=color, ms=5.60, markeredgewidth=.45,
                        markeredgecolor="white", linestyle="none", zorder=3)
            # Contrast triangle vs circle throughout. In A, IDs are a reference only.
            assert keys[i][0][0] == BLUE and keys[i][-1][0] == PLUM
            delta = f"{values[-1] - values[0]:+.3f}".replace("-", "−")
            ax.text(1.183, row, delta, transform=ax.get_yaxis_transform(),
                    fontsize=8.50, va="center", ha="center", weight="bold")
    out = HERE.parents[1] / "outputs"
    out.mkdir(exist_ok=True)
    fig.savefig(out / "mechanism.png", dpi=230)
    fig.savefig(out / "mechanism.pdf",
                metadata={"CreationDate": None, "ModDate": None, "Creator": "Matplotlib"})
    plt.close(fig)


if __name__ == "__main__":
    main()
