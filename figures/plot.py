"""Build the NHANES panels from final program estimates. No participant data."""

from pathlib import Path
import json
import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd
from figure_style import apply_style, INK, VIRTUAL

apply_style()
DIR = Path(__file__).resolve().parent
R = DIR / "inputs"
OUT = DIR.parent / "outputs"
OUT.mkdir(exist_ok=True)
BLUE = VIRTUAL
PURPLE = "#743B84"
GREY = "#657582"
LIGHT = "#BAC9D8"
EP = pd.read_csv(R / "endpoints.csv").set_index(["metric", "cell"])
data = pd.read_csv(R / "results.csv").query("stage==2").copy()
assert not data.duplicated(["metric", "key", "cell"]).any() and data.key.nunique() == 18


def scores(metric):
    df = data[data.metric == metric].set_index(["key", "cell"]).sort_index()
    assert np.allclose(df.error, (df.agent - df.reference).abs())
    assert np.allclose(df.control_error, (df["product"] - df.reference).abs())
    return df[["product", "agent"]].sub(df.reference, axis=0)


three, two = scores("group3"), scores("group2")
exact = two - three
assert len(three) == 108 and np.isfinite(exact.values).all()
blocks = (
    pd.read_csv(R / "blocks.csv").groupby("key")[["product_mae", "one_pair_mae", "two_pair_mae", "agent_mae"]].mean()
)
assert np.allclose(three.abs().groupby(level=0).mean(), blocks.iloc[:, [0, 3]])


def pair_stats(s):
    a = s.abs().groupby(level=0).mean()
    return dict(
        mae=a.mean().to_dict(),
        n_programs_closer=int((a.agent < a["product"]).sum()),
        n_cells_closer=int((s.agent.abs() < s["product"].abs()).sum()),
        by_cell=s.groupby(level=1).mean().to_dict(),
    )


def audit():
    win = lambda d: d.agent.abs() < d["product"].abs()
    a = {k: pair_stats(s) for k, s in zip(("at_least_three", "exactly_two", "at_least_two"), (three, exact, two))}
    a["opposite_signed"] = ((three * exact) < 0).sum().to_dict()
    a["both_components_closer_but_sum_worse"] = int(
        (win(three) & win(exact) & (two.agent.abs() > two["product"].abs())).sum()
    )
    a["stepwise_improved"] = int((np.diff(blocks.to_numpy(), axis=1) < 0).all(axis=1).sum())
    a["block_means"] = blocks.mean().to_dict()
    a["slopes"] = {}
    for predictor in ("BMXBMI", "SMQ020", "PAQ650"):
        s = scores("slope_" + predictor).abs().groupby(level=1).mean()
        a["slopes"][predictor] = dict(mae=s.mean().to_dict(), closer=int((s.agent < s["product"]).sum()))
    tot = pd.concat([scores("slope_" + p) for p in ("BMXBMI", "SMQ020", "PAQ650")]).abs().groupby(level=0).mean()
    a["slopes"]["overall"] = dict(mae=tot.mean().to_dict(), closer=int((tot.agent < tot["product"]).sum()))
    print(
        json.dumps(
            {k: v if not isinstance(v, dict) else {n: t for n, t in v.items() if n != "by_cell"} for k, v in a.items()}
        )
    )
    (OUT / "recheck.json").write_text(json.dumps(a, indent=2), encoding="utf8")


def done(fig, stem):
    for suffix in (".pdf", ".png"):
        fig.savefig(OUT / (stem + suffix), bbox_inches="tight", dpi=190, pad_inches=0.025)
    plt.close(fig)


def axes(ax, ticks, n, labels=None, zero=True):
    ax.spines[:].set_visible(False)
    ax.set_yticks(range(n), labels or [""] * n)
    ax.set_ylim(n - 0.53, -0.53)
    ax.tick_params(axis="y", length=0, pad=4, labelsize=8.6)
    ax.tick_params(axis="x", length=0, pad=3, labelsize=8.3)
    ax.set_xticks(ticks)
    for j in range(n):
        ax.axhline(j, color="#E0E6EA", lw=0.5, zorder=0)
    if zero:
        ax.axvline(0, color="#747A84", lw=0.7, zorder=0)


def legends(fig, x, y, interval=False, slopes=False):
    items = [
        Line2D([], [], marker="s", ms=4, mfc="white", mec=PURPLE, ls="", mew=1.1, label="Independent"),
        Line2D([], [], marker="o", ms=4.8, mfc=BLUE, mec=BLUE, ls="", label="Joint model"),
    ]
    if interval:
        items += [Line2D([], [], marker="D", ms=3.8, mfc=INK, mec=INK, c=INK, lw=1, label="Measured (95% range)")]
    if slopes:
        items += [
            Line2D([], [], marker="D", ms=3.8, mfc=INK, mec=INK, ls="", label="Measured"),
            Line2D([], [], marker=".", ms=5, c="#809DB8", ls="", label="Individual programs"),
        ]
    fig.legend(
        handles=items,
        loc="center",
        bbox_to_anchor=(x, y),
        ncol=len(items),
        handletextpad=0.35,
        columnspacing=1,
        handlelength=1.25,
        frameon=False,
        fontsize=8.6,
    )


cells = ["F20", "F40", "F60", "M20", "M40", "M60"]
labels = ["Women 20–39", "Women 40–59", "Women 60–79", "Men 20–39", "Men 40–59", "Men 60–79"]


def clustering():
    f = plt.figure(figsize=(7, 4.25))
    f.text(0.002, 0.958, "A   At least three markers", fontsize=10.7, weight="bold")
    f.text(0.525, 0.958, "B   Absolute error by program", fontsize=10.7, weight="bold")
    legends(f, 0.25, 0.898, True)
    p = f.add_axes([0.132, 0.553, 0.337, 0.3])
    axes(p, [0, 10, 20, 30, 40], 6, labels, False)
    p.set_xlim(-1, 41)
    for i, g in enumerate(cells):
        t = EP.loc["group3", g]
        v = pd.read_csv(R / "measured.csv").set_index("feature").loc[g + "_n3"]
        assert v.lo < v.measured < v.hi and np.isclose(t.reference, v.measured)
        p.plot([v.lo, v.hi], [i - 0.18] * 2, c=INK, lw=0.95)
        p.plot(t.reference, i - 0.18, "D", c=INK, ms=3.55)
        p.plot([t["product"], t.agent], [i + 0.17] * 2, c=GREY, lw=0.87)
        p.plot(t["product"], i + 0.17, "s", mec=PURPLE, mfc="white", mew=1, ms=4)
        p.plot(t.agent, i + 0.17, "o", c=BLUE, ms=4.35)
    p.set_xlabel("Participants (%)", labelpad=1, fontsize=8.7)
    for j, (s, tit) in enumerate([(three, "At least 3"), (exact, "Exactly 2"), (two, "At least 2")]):
        q = f.add_axes([0.565 + j * 0.155, 0.553, 0.121, 0.30])
        q.set_title(tit, weight="bold", fontsize=9, pad=5)
        q.spines[:].set_visible(False)
        q.set_ylim(0, 8.4)
        q.set_xlim(-0.33, 1.33)
        q.set_yticks([0, 2, 4, 6, 8], ["0", "2", "4", "6", "8"] if not j else [""] * 5)
        q.set_xticks([0, 1], ["Ind.", "Joint"])
        q.tick_params(axis="both", length=0, labelsize=8.2, pad=3)
        q.grid(axis="y", lw=0.45, color="#D9E0E6")
        pair = s.abs().groupby(level=0).mean()
        for row in pair.values:
            q.plot([0, 1], row, color=LIGHT, lw=0.62, marker=".", ms=2.75)
        m = pair.mean()
        q.plot([0, 1], m, c=INK, lw=1.25)
        for k, (v, co, ma) in enumerate(zip(m, [PURPLE, BLUE], ["s", "o"])):
            q.plot(k, v, ma, mfc="white" if k == 0 else co, mec=co, ms=4.7, mew=1.22)
            off = 6 if k == 0 else -11
            q.annotate(
                f"{v:.2f}",
                (k, v),
                xytext=(0, off),
                textcoords="offset points",
                ha="center",
                color=co,
                fontsize=8.5,
                weight="bold",
                bbox=dict(fc="white", ec="none", pad=0.25),
            )
        if not j:
            q.set_ylabel("MAE (pp)", labelpad=1.2, fontsize=8.75)
    f.text(0.002, 0.384, "C   How the two errors combine", fontsize=10.7, weight="bold")
    legends(f, 0.798, 0.394)
    for j, (s, tit) in enumerate([(three, "At least 3"), (exact, "Exactly 2"), (two, "At least 2")]):
        a = f.add_axes([0.133 + 0.296 * j, 0.098, 0.255, 0.213])
        axes(a, [-10, -5, 0, 5, 10], 6, labels if j == 0 else None)
        a.set_xlim(-11, 11)
        a.set_title(tit, fontsize=9, weight="bold", pad=4)
        for i, g in enumerate(cells):
            t = s.xs(g, level=1).mean()
            if i == 4:
                a.axhspan(3.55, 4.45, color="#E8EFF7", zorder=-1)
            a.plot(t, [i, i], c=GREY, lw=0.85)
            a.plot(t["product"], i, "s", mfc="white", mec=PURPLE, mew=1, ms=3.9)
            a.plot(t.agent, i, "o", color=BLUE, ms=4.2)
    f.text(0.411, 0.325, "+", ha="center", weight="bold", fontsize=11)
    f.text(0.706, 0.325, "=", ha="center", weight="bold", fontsize=11)
    f.text(
        0.555,
        0.01,
        "Mean signed error (percentage points)     •     negative values indicate underestimation",
        ha="center",
        fontsize=8.5,
    )
    done(f, "clustering")


def associations():
    f = plt.figure(figsize=(7, 2.9))
    legends(f, 0.49, 0.955, slopes=True)
    names = ["HDL", "HbA1c", "Systolic BP", "Uric acid", "Creatinine", "Hemoglobin", "White cells", "GGT"]
    for j, (x, title) in enumerate(
        [("BMXBMI", "A   Body mass index"), ("SMQ020", "B   Lifetime smoking"), ("PAQ650", "C   Vigorous recreation")]
    ):
        a = f.add_axes([0.129 + 0.299 * j, 0.166, 0.26, 0.627])
        a.set_title(title, fontsize=9.7, pad=6, weight="bold")
        axes(a, [-0.4, -0.2, 0, 0.2, 0.4] if j == 0 else [-0.1, 0, 0.1, 0.2, 0.3], 8, names if j == 0 else None)
        a.set_xlim((-0.47, 0.45) if j == 0 else (-0.2, 0.35))
        s = EP.loc["slope_" + x]
        assert s.low.min() > a.get_xlim()[0] and s.high.max() < a.get_xlim()[1]
        for i, y in enumerate(["LBDHDD", "LBXGH", "SBP", "LBXSUA", "LBXSCR", "LBXHGB", "LBXWBCSI", "LBXSGTSI"]):
            t = s.loc[y]
            w = data.loc[(data.metric == "slope_" + x) & (data.cell == y), "agent"].values
            assert len(w) == 18 and np.isclose(w.mean(), t.agent)
            a.scatter(w, i + 0.295 + (np.arange(18) * 5 % 17 - 8) * 0.011, s=6, c="#809DB8", lw=0)
            a.plot(t.reference, i - 0.24, "D", c=INK, ms=3.8)
            a.plot([t["product"], t.agent], [i + 0.035] * 2, c=GREY, lw=1)
            a.plot(t["product"], i + 0.035, "s", mfc="white", mec=PURPLE, ms=4.4, mew=1.15)
            a.plot(t.agent, i + 0.035, "o", color=BLUE, ms=4.5)
        avg = s[["control_error", "error"]].mean()
        f.text(
            0.259 + 0.299 * j,
            0.078,
            f"MAE   {avg.iloc[0]:.3f}   →   {avg.iloc[1]:.3f}",
            ha="center",
            fontsize=8.5,
            weight="bold",
        )
    f.text(0.56, 0.005, "Standardized regression coefficient", ha="center", fontsize=8.7)
    done(f, "associations")


if __name__ == "__main__":
    audit()
    clustering()
    associations()
