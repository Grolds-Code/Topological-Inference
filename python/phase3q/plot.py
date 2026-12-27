"""Generate a vector plot directly from the county ledger."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root = Path(__file__).parent
with (root/'counties.csv').open() as f:
    rows = list(csv.DictReader(f))
plt.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'phase3q','font.family':'DejaVu Sans',
                     'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
                     'axes.edgecolor':'#adbac3','text.color':'#18334a','axes.labelcolor':'#18334a'})
fig, axes = plt.subplots(1,2,figsize=(10,4.9),sharey=True)
fig.subplots_adjust(top=.73,bottom=.19,left=.08,right=.97,wspace=.13)
fig.text(.06,.92,'How many uncertain answers did each inspection strategy settle?',fontsize=15,weight='bold')
styles = [('adaptive','Adaptive','#007766','o'),('fixed','Fixed ranking','#235a9e','s'),
          ('geographic','Geographic','#be590f','^'),('degree','Degree','#784591','D'),
          ('random10','Random mean','#64737e','x')]
for ax,mode in zip(axes,('random','cluster')):
    for method,label,color,marker in styles:
        group = [r for r in rows if r['mask']==mode and r['method']==method]
        n = sum(int(r['ambiguous']) for r in group)
        values = [100*sum(float(r['b'+str(i)]) for r in group)/n for i in range(1,6)]
        ax.plot(range(1,6),values,label=label,color=color,marker=marker,lw=2.4 if method=='adaptive' else 1.7,
                linestyle='--' if method=='random10' else '-',ms=5)
    title = 'Random' if mode=='random' else 'Clustered'
    ax.set_title(f'{title} deletion  ·  {n:,} ambiguous queries',fontsize=11,loc='left',weight='bold')
    ax.set(xticks=range(1,6),ylim=(0,100),xlabel='Ward observation budget per draw')
    ax.set_axisbelow(True)
    ax.grid(axis='y',color='#dae1e6')
    ax.tick_params(length=0,pad=6)
axes[0].set_ylabel('Resolved (%)')
fig.legend(*axes[0].get_legend_handles_labels(),ncol=5,loc='upper left',bbox_to_anchor=(.05,.9),frameon=False)
fig.text(.06,.035,'Controlled deletion across 47 Kenyan county graphs. One inspection reveals four schedule flags. Queries can recur.',fontsize=9)
fig.savefig(root/'resolution.svg',metadata={'Date':None})
