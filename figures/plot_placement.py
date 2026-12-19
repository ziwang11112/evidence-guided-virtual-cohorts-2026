"""Draw the NHIS appendix figure from all 30 unrestricted programs."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from figure_style import apply_style, VIRTUAL, SECONDARY, INK

apply_style()
ROOT = Path(__file__).resolve().parent
with (ROOT.parent / "studies" / "reuse" / "pair_detail.csv").open(encoding="utf-8") as fp:
    rows = [r for r in csv.DictReader(fp) if r["program"][1] in "PCXYZ"]
assert len(rows) == 450 and len(set(r["program"] for r in rows)) == 30
labels = {
    "coronary heart disease":"CHD", "heart attack":"Heart attack",
    "high cholesterol":"High cholesterol", "hypertension":"Hypertension",
    "diabetes":"Diabetes", "stroke":"Stroke"
}
def mean_gain(pair, key):
    v = [float(r[key]) - float(r["original"]) for r in rows if r["pair"] == pair]
    assert len(v)==30
    return np.mean(v)
names = sorted({r["pair"] for r in rows}, key=lambda s: -mean_gain(s,"gaussian"))
assert len(names)==15
caption = [" + ".join(labels[item] for item in pair.split(" + ")) for pair in names]
fig=plt.figure(figsize=(9.5,4.2))
for j,(x,name,title) in enumerate([(.303,"all_mean","A   Reassigned links"),(.680,"gaussian","B   Single Gaussian factor")]):
    ax=fig.add_axes([x,.126,.295,.781])
    v=np.array([mean_gain(p,name) for p in names])
    ax.set_xlim(-.24,1.31)
    ax.set_ylim(len(v)-.5,-.5)
    ax.set_xticks([0,.5,1.],["0","0.5","1.0"])
    ax.set_yticks(range(len(v)),caption if not j else [""]*len(v))
    ax.tick_params(axis="y",length=0,labelsize=8.45,pad=3)
    ax.tick_params(axis="x",length=2,labelsize=8,pad=2)
    for side in ("right","left","top"):ax.spines[side].set_visible(False)
    for y in range(len(v)):
        ax.axhline(y,color="#DFE2E8",lw=.46,zorder=0)
    ax.axvline(0,lw=.7,color=INK,zorder=1)
    for i,val in enumerate(v):
        ax.plot([0,val],[i,i],color=VIRTUAL if val>=0 else SECONDARY,lw=1.3,zorder=2)
        ax.plot(val,i,marker="o" if val>=0 else "s",color=VIRTUAL if val>=0 else SECONDARY,
                ms=3.8,markeredgewidth=0,zorder=3)
    ax.set_title(title,loc="left",size=9.7,pad=5)
    num=int(np.argmax(v))
    ax.text(v[num]-.037,num,f"{v[num]:+.2f}",va="center",ha="right",
            size=8.2,weight="bold",bbox=dict(facecolor="white",edgecolor="none",pad=.3))
    ax.set_xlabel("Reduction in MAE (pp)",size=8.7,labelpad=1.7)
fig.text(.013,.928,"Pair of reported conditions",weight="bold",size=9.6)
out = ROOT.parent / "outputs"
out.mkdir(exist_ok=True)
fig.savefig(out/"placement.pdf",metadata={"CreationDate":None,"ModDate":None})

fig.savefig(out/"placement.png", dpi=185)
plt.close(fig)
