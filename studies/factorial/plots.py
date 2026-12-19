"""Render publication figures from aggregate scores and the Block 1 illustration."""
import csv, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.lines import Line2D
from matplotlib.colors import LinearSegmentedColormap,TwoSlopeNorm
D=Path(__file__).resolve().parent
if (D.parent/'figure_style.py').exists():
    sys.path.insert(0,str(D.parent))
    try:
        from figure_style import apply_style
        apply_style()
    except (RuntimeError,FileNotFoundError,ValueError):
        pass
dest=D.parents[1] if D.parent.name=='reproduction' else D.parents[1]/'outputs'
dest.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({'font.size':9,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,
                     'axes.spines.left':False,'axes.spines.bottom':False})
blue='#004488'; plum='#79388B'; black='#171717'; rule='#B9C6D6';grid='#D5DEE8'
def data(name):
    with (D/(name+'.csv')).open(encoding='utf8')as f:return list(csv.DictReader(f))
rows=data('scores')
studies=['BRFSS','NSCH','NHIS','HINTS']
def field(s,t):
    d={(int(r['block']),r['arm']):float(r[t])for r in rows if r['study']==s}
    a,b,c,e=np.array([[d[j,x]for j in range(1,7)]for x in 'ABCD'])
    return np.array([(b-a+e-c)/2,(c-a+e-b)/2])
def save(fig,n):
    fig.savefig(dest/(n+'.pdf'),metadata={'CreationDate':None,'ModDate':None,'Creator':'Matplotlib'})
    fig.savefig(dest/(n+'.png'),dpi=220)
    plt.close(fig)
def box(w,h):
    fig,ax=plt.subplots(figsize=(w/100,h/100))
    ax.set_position([0,0,1,1]);ax.set(xlim=(0,w),ylim=(0,h));ax.axis('off')
    def word(x,y,s,n=8.9,b=False,c=black,ha='left'):
        ax.text(x,y,s,fontsize=n,ha=ha,va='center',weight='bold'if b else 'normal',color=c)
    return fig,ax,word
def story():
    row=data('EXAMPLE')[1]
    assert row['age']=='45-64'
    fig,ax,word=box(700,137)
    ax.plot([0,700],[135,135],c=rule,lw=.65)
    for x in (172,484):ax.plot([x,x],[3,127],lw=.65,c=rule)
    for x,s in [(2,'Same evidence'),(187,'How two programs link the same items'),(498,'Adults reporting both (%)')]:
        word(x,119,s,9.7,True)
    word(2,95,'Adults aged 45–64',9.1,True)
    for k,(s,f) in enumerate([('High blood pressure','bp_pct'),('Diabetes or high','glucose_pct')]):
        word(2,74-k*19,s,8.7)
        word(162,74-k*19,'%.2f%%'%float(row[f]),8.7,True,blue,'right')
    word(2,40,'blood sugar',8.7)
    word(2,14,'Overlap withheld',8.7,True)
    for sign,x,co,name in [(0,252,blue,'Descriptions'),(1,414,plum,'Item IDs')]:
        word(x,96,name,9.1,True,co,'center')
        for j in range(3):
            a=x+(j-1)*42
            ax.plot([x,a],[73,54],lw=.85,color=co,zorder=1)
            if not sign: ax.plot([x,a],[18,36],lw=1.05,color=blue,zorder=1)
            ax.add_patch(FancyBboxPatch((a-18.5,35.5),37,18,boxstyle='round,pad=.1,rounding_size=3',lw=.65,facecolor='white',edgecolor=co,zorder=2))
            word(a,44.5,(['BP','Sugar','Heart'] if not sign else ['X2','X5','X6'])[j],8.05,True,black,'center')
        word(x,80,'General factor',8.35,False,black,'center')
        word(x,10,'Cardiometabolic factor' if not sign else 'Equal loadings',8.25,True,co,'center')
    for i,(lab,col,marker,key)in enumerate([('Names',blue,'o','block1_A'),('IDs',plum,'s','block1_B'),('Survey',black,'D','study_pct')]):
        num=float(row[key]);y=91-i*32
        word(498,y,lab,8.65,True if i==2 else False)
        word(698,y,'%.2f%%'%num,8.65,True,col,'right')
        ax.plot([548,647],[y,y],lw=.7,color=rule,zorder=0)
        ax.scatter(548+(num-10)*16.5,y,s=23,marker=marker,color=col,zorder=3)
    for j in (10,12,14,16):
        x=548+(j-10)*16.5;word(x,8,str(j),7.9,False,black,'center')
        ax.plot([x,x],[19,98],lw=.5,color=grid,zorder=0)
    save(fig,'decision')
def effects():
    fig,axs=plt.subplots(1,2,figsize=(7,2.49))
    fig.subplots_adjust(left=.085,right=.987,bottom=.192,top=.747,wspace=.16)
    for idx,ax in enumerate(axs):
        ax.set_title(['A   Co-occurrence of specific pairs','B   Count thresholds (≥2 and ≥3)'][idx],loc='left',pad=6,fontsize=9.6,weight='bold')
        ax.set_yticks(range(4),studies if idx==0 else ['']*4)
        ax.tick_params(labelsize=8.6,length=0,pad=4)
        ax.get_yticklabels()[-1].set_weight('bold')
        ax.set_ylim(3.54,-.54)
        ax.axhspan(2.5,3.54,color='#F1F4FA',zorder=-2)
        ax.set_xlim([(-.22,.54),(-.52,1.67)][idx])
        ax.set_xticks([[-.15,0,.15,.30,.45],[-.4,0,.4,.8,1.2,1.6]][idx])
        ax.grid(axis='x',lw=.48,c=grid);ax.set_axisbelow(True)
        ax.axvline(0,c='#424F60',lw=.85,zorder=1)
        for y in [.5,1.5,2.5]:ax.axhline(y,c=rule,lw=.45)
        for j,s in enumerate(studies):
            arr=field(s,['pair','count'][idx])
            for k,(co,z) in enumerate(zip([blue,plum],arr)):
                y=j+[-.166,.166][k]
                ax.plot([z.min(),z.max()],[y,y],lw=.76,c=co,zorder=2)
                ax.scatter(z,y+np.linspace(-.07,.07,6),edgecolors=co,facecolors='white',s=10,lw=.7,zorder=3)
                ax.scatter(z.mean(),y,marker='D',color=co,s=27,lw=.55,edgecolor='white',zorder=5)
        ax.set_xlabel('Reduction in mean absolute error (pp)',fontsize=8.8,labelpad=4)
    h=[Line2D([],[],color=co,lw=2,label=lab)for co,lab in [(blue,'Item descriptions'),(plum,'Choice of model family')]]
    h+=[Line2D([],[],marker=m,lw=0,mec=black,mfc=c,label=l,markersize=4.6)for m,c,l in [('o','white','Matched block'),('D',black,'Mean')]]
    fig.legend(handles=h,loc='upper center',bbox_to_anchor=(.5,1.016),frameon=False,ncol=4,fontsize=8.8,columnspacing=1.65,handletextpad=.5,handlelength=1.48)
    save(fig,'effects')
def allocation():
    fig,ax,word=box(700,233)
    word(2,221,'A   Which HINTS pairs benefit from descriptions?',9.6,True)
    word(354,221,'B   Preserving each program’s item and count rates',9.6,True)
    ax.plot([341,341],[2,229],color=rule,lw=.65)
    names=['High glucose','High BP','Heart history','Lung history','Mental health','Cancer']
    keys=['glucose','blood_pressure','heart','lung','mental_health','cancer']
    cells={}
    for row in data('pair_errors'):
        if row['study']!='HINTS':continue
        a,b,c,d=map(float,[row[k]for k in 'ABCD'])
        u,v=map(keys.index,row['pair'].split('+'))
        cells[u,v]=(b-a+d-c)/2
    assert len(cells)==15
    def tile(x,y,t):
        val=np.sqrt(min(1.,abs(t)/1.78))
        color=np.array([0,68,136] if t>0 else [156,53,78])/255
        fill=(1-val)*np.array([.981,.986,.996])+val*color
        ax.add_patch(plt.Rectangle((x-22.5,y-12.5),45,25,fc=fill,ec='white',lw=1))
        word(x,y,('%+.2f'%t).replace('-','−'),8.6,True,'white' if val>.57 else black,'center')
    for j in range(1,6):word(77+45*j,192,str(j),8.7,True,ha='center')
    for k in range(1,6):
        word(3,170-25*(k-1),str(k+1)+'   '+names[k],8.9)
        for j in range(k):tile(122+45*j,170-25*(k-1),cells[j,k])
    word(159,170,'1   High glucose',8.7,True)
    word(208,145,'Lower error',8.5,True,blue)
    word(242,120,'Higher error',8.3,True,'#993348')
    word(3,33,'Cells show the reduction in pair error (pp).',8.6)
    word(3,13,'Read each row against the numbered column.',8.6)
    for j,(label,co,m) in enumerate([('Agent',blue,'o'),('Maximum entropy',plum,'s')]):
        x=[402,511][j]
        ax.scatter(x,192,c=co,s=22,marker=m)
        word(x+11,192,label,8.8,True)
    start=489;scale=494
    for v in [0,.1,.2,.3]:
        x=start+v*scale
        ax.plot([x,x],[46,174],lw=.68,c=grid if v else '#4D596A')
        word(x,33,'%.1f'%v,8.2,ha='center')
    for k,s in enumerate(studies):
        a=field(s,'exact_pair')[0].mean();b=field(s,'count_matched_pair')[0].mean()
        y=160-34*k
        if k==3:ax.axhspan(y-15,y+15,xmin=.50,xmax=1,color='#EFF4FB',zorder=-3)
        word(353,y,s,8.9,k==3)
        ax.plot([start+scale*b,start+scale*a],[y,y],c='#9EABBC',lw=1,zorder=1)
        for val,co,marker,mul in [(a,blue,'o',1),(b,plum,'s',-1)]:
            x=start+val*scale
            ax.scatter(x,y,marker=marker,c=co,s=24,zorder=4)
            word(x+mul*9,y,('%+.3f'%val).replace('-','−'),8.55,True,co,'left' if mul==1 else 'right')
    word(530,12,'Reduction in pair error from descriptions (pp)',8.75,ha='center')
    save(fig,'allocation')
if __name__=='__main__':
    story();effects();allocation()
