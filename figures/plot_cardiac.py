"""Draw the NHIS 2024 link placement figure from the archived 1X program."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from figure_style import apply_style, VIRTUAL, SECONDARY, INK

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "reuse" if (ROOT / "reuse").is_dir() else ROOT.parent / "studies" / "reuse"
OUT = ROOT.parent if DATA.parent == ROOT else ROOT.parent / "outputs"
sys.path.insert(0, str(DATA))
from cardiac import calculate

apply_style()
portable = OUT.name == "outputs"
fig = plt.figure(figsize=(9.4, 2.48) if portable else (7.05, 1.96))
pred, ref, diff = calculate()
font = 9.3 if portable else 9.05

def heading(x, s):
    fig.text(x, .905, s, size=10.3, weight="bold")

def axes_style(ax):
    for k in ('top', 'right'):
        ax.spines[k].set_visible(False)
    ax.tick_params(length=2, pad=2, labelsize=8.2)
    ax.set_axisbelow(True)
    ax.grid(axis='y', color='#E0E3E8', lw=.45)

# Nonzero links in the original 1X source. The form is a factor model,
# and a line is an association through a factor, not a directed effect.
heading(.008, "A   Factors chosen by the agent")
net = fig.add_axes([.003, .107, .317, .727])
net.set_axis_off()
net.set(xlim=(0, 1), ylim=(-.55, 5.55))
ys = [5,4,3,2,1,0]
item = ["Hypertension","High cholesterol","Diabetes","Stroke","Heart attack","CHD"]
groups = [(2.5,"General",range(6),'#7B8794'),(4.6,"Metabolic",[0,1,2],'#665489'),
          (.6,"Cardiac",[3,4,5],VIRTUAL)]
for y, label, items, color in groups:
    for i in items:
        weight = 1.6 if label == 'Cardiac' and i != 3 else .84
        net.plot([.341,.541],[y,ys[i]],color=color,lw=weight,zorder=1,
                 ls=(0,(2,1)) if label == 'Cardiac' and i==3 else '-')
    net.scatter(.341, y, s=34, color=color,zorder=3, edgecolor="white", lw=.5)
    net.text(.298,y,label,va='center',ha='right',size=font,weight='bold')
for i,y in enumerate(ys):
    net.scatter(.541,y,s=16,marker="s",color=INK,edgecolor="white",lw=.5,zorder=3)
    net.text(.58,y,item[i],va='center',size=font,weight="bold" if i >=4 else "normal")

heading(.340,"B   Reporting both at age 65+")
ax = fig.add_axes([.39,.220,.25,.575])
axes_style(ax)
ax.hist(pred,bins=np.arange(1.8,6.5,.15),color="#94AFCC",rwidth=.92,zorder=2)
ax.set(xlim=(1.87,6.39),ylim=(0,178),xticks=range(2,7),yticks=[0,75,150])
ax.set_ylabel('Assignments',labelpad=1,size=8.7)
ax.set_xlabel('CHD and heart attack (%)',labelpad=1,size=8.7)
for val, label, height, offset, color in [(pred[0],"Agent",107,-.065,VIRTUAL),(ref,"Survey",168,-.065,INK)]:
    ax.plot([val,val],[0,height],lw=1.15,color=color,ls='-' if color==VIRTUAL else (0,(2,1)))
    ax.text(val+offset,height,label+f' {val:.2f}',va='top',ha='right',color=INK,size=8.6,weight='bold',
            bbox=dict(fc='white',ec='none',pad=.2))
heading(.685,"C   Contribution of this pair")
ax = fig.add_axes([.743,.220,.237,.575])
axes_style(ax)
ax.set(xlim=(-.31,1.30),ylim=(-.26,.185),yticks=[-.2,-.1,0,.1],xticks=[0,1])
ax.set_xticklabels(["All 15 pairs","Other 14"])
ax.set_ylabel("MAE reduction (pp)",labelpad=1,size=8.7)
ax.axhline(0,color=INK,lw=.73,ls=(0,(2,1)))
ax.plot([0,1],diff, lw=.64, color="#9AA8BA",marker="o",ms=2.55,zorder=2)
means=diff.mean(1)
ax.plot([0,1],means,color=INK,lw=1.5,zorder=3)
for i,y in enumerate(means):
    ax.scatter(i,y,color=VIRTUAL if y>0 else SECONDARY,marker="D",s=35,edgecolor='white',lw=.55,zorder=4)
    ax.annotate(f"{y:+.3f}".replace('-', '−'),(i,y),xytext=((3,9) if i==0 else (-3,-10)),
                ha="center",va="center",weight='bold',size=8.55,textcoords="offset points",
                bbox=dict(fc='white',ec='none',pad=.28))
OUT.mkdir(exist_ok=True)
fig.savefig(OUT/'cardiac.pdf',metadata={"CreationDate":None,"ModDate":None})
if portable:
    fig.savefig(OUT/'cardiac.png',dpi=180)
plt.close(fig)
