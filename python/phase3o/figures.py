"""Exploratory query correction and publication graphics."""
import csv
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from .repair import ROOT, load

plt.rcParams.update({'pdf.fonttype':42, 'font.size':10, 'axes.spines.top':False,
                     'axes.spines.right':False,'axes.edgecolor':'#b2bcc5',
                     'text.color':'#153248','axes.labelcolor':'#153248'})



def render(areas):
    with (ROOT/'audit.csv').open() as f:
        rows = list(csv.DictReader(f))
    fig, axes = plt.subplots(1,2,figsize=(8,3.15),sharex=True,layout='constrained')
    geo, maps = plt.subplots(1,2,figsize=(8,4.4),layout='constrained')
    pts = np.array([r[1] for a in areas.values() for r in a])
    for mode, ax, panel in zip(('random','cluster'),axes,maps):
        title = 'Random deletion' if mode=='random' else 'Clustered deletion'
        group = [r for r in rows if r['mask']==mode]
        vals = []
        for rule in ('induced','rebuilt','repaired','projected'):
            sub = [r for r in group if r['method']==('rebuilt' if rule=='projected' else rule)]
            def total(k):
                return sum(int(r[k]) for r in sub)
            fp, fn = total('false_yes'), total('false_no')
            if rule=='projected':
                fp -= total('strict_gain')
                fn -= total('strict_loss')
                assert fp + fn == total('ambiguous_errors')
            vals.append(np.array([fp,fn])*1000/total('queries'))
            print(mode,rule,total('queries'),fp,fn,fp+fn)
        left = np.zeros(4)
        for v,color,label in zip(np.array(vals).T,['#b85220','#216789'],['False yes','False no']):
            ax.barh(range(4),v,left=left,height=.56,color=color,label=label)
            left += v
        for i,v in enumerate(left):
            ax.text(v+4,i,f'{v:.1f}',va='center',fontsize=9)
        ax.set(yticks=range(4),yticklabels=['Induced','Rebuilt','Edge repair','Query repair'] if ax==axes[0] else [],
               xlim=(0,265),xticks=[0,50,100,150,200],xlabel='Errors per 1,000 queries')
        ax.invert_yaxis()
        ax.set_title(title,loc='left',weight='bold')
        if ax==axes[1]: ax.legend(frameon=False,loc='lower right',fontsize=8)
        panel.scatter(*pts.T,s=3,color='#b7c6cd',linewidth=0)
        delta = {}
        for r in group:
            if r['method']=='induced' or not int(r['queries']):
                continue
            d = 1000*(int(r['false_yes'])+int(r['false_no']))/int(r['queries'])
            name = r['county']
            delta[name] = delta.get(name,0)+d*(1 if r['method']=='repaired' else -1)
        print(mode,'better tied worse',*[sum(np.sign(v)==j for v in delta.values()) for j in (-1,0,1)])
        for name,v in sorted(delta.items(),key=lambda item:-abs(item[1])):
            x,y = np.median([r[1] for r in areas[name]],axis=0)
            panel.scatter(x,y,s=16+abs(v)*3,color=('#14776e' if v<0 else '#b85220' if v>0 else '#87929b'),
                          edgecolor='white',linewidth=.55)
        panel.set(aspect='equal',xlabel='Longitude (degrees east)',ylabel='Latitude (degrees north)')
        panel.set_title(title,loc='left',weight='bold')
    for label,col in zip(['Fewer errors','No change','More errors'],['#14776e','#87929b','#b85220']):
        maps[1].scatter([],[],color=col,s=32,label=label)
    maps[1].legend(loc='lower left',frameon=False,fontsize=8)
    for f,name in ((fig,'errors'),(geo,'geography')):
        f.savefig(ROOT/(name+'.pdf'),metadata={'CreationDate':None})


if __name__=='__main__':
    render(load(sys.argv[1] if len(sys.argv)>1 else None))
