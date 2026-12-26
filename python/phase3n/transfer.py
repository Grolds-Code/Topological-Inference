"""Additional transportability endpoint from an external aggregate table."""
import io,csv,sys
import numpy as np
from .study import source,norm,load,geometry,graph,tally,ConvexHull


def run(folder):
    coords = {name:xy for name,xy,_ in load(folder)['Siaya']}
    a = list(csv.DictReader(io.StringIO(source('si',folder))))
    assert len(set(norm(r['shapeName']) for r in a))==len(a)==30
    x,d,rim = geometry(np.array([coords[norm(r['shapeName'])] for r in a]))
    p = np.array([float(r['PCT_5KM']) for r in a])
    y = np.stack([p>=80,p>=50,p>=90,np.array([int(r['FAC_COUNT']) for r in a])>=3])
    radius = np.median(np.sort(d,axis=1)[:,3])
    def link(z,dist,k):
        if k=='radius':
            return tuple(tuple(np.flatnonzero((row>0)&(row<=radius))) for row in dist)
        return graph(z,dist,k)
    rng = np.random.default_rng(1372201)
    masks = [~np.isin(np.arange(30),rng.choice(30,9,replace=False)) for _ in range(1000)]
    print('rule endpoint positive_wards queries certain_separated strict rebuilt_rim certain_connected lost_fixed lost_rebuilt masks_with_strict')
    for k in [3,'D','radius']:
        full = link(x,d,k)
        counts = []
        for keep in masks:
            xx = x[keep]
            counts.append(tally(full,rim,y,keep,link(xx,d[keep][:,keep],k),set(ConvexHull(xx).vertices)))
        mat = np.stack(counts)
        for j,name in enumerate(['pct80','pct50','pct90','count3']):
            print(k,name,y[j].sum(),*mat[:,j,:].sum(0),(mat[:,j,2]>0).sum())


if __name__=='__main__':
    run(sys.argv[1] if len(sys.argv)>1 else None)
