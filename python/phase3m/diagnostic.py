"""Decompose edge replacement and hull replacement without ranking sites."""
import sys
import numpy as np
from .study import load,geometry,graph,tasks,labels


def run(coords,data,groups):
    keep = (data>=0).all(0)
    x,d,rim = geometry(coords)
    original = graph(x,d,3)
    pairs = tasks(data,rim)
    ref = labels(original,rim,data,pairs)
    uncertain = [p for p,y in zip(pairs,ref) if y<0]
    for val in (0,1):
        counts = []
        for i in np.flatnonzero(~keep):
            one = data.copy()
            one[:,i] = val
            counts.append(int((labels(original,rim,one,uncertain)>=0).sum()))
        print('one site set to',val,'resolved min median max',min(counts),np.median(counts),max(counts))
    ids = np.flatnonzero(keep)
    remap = {old:new for new,old in enumerate(ids)}
    induced = tuple(tuple(remap[j] for j in original[i] if keep[j]) for i in ids)
    oldrim = {remap[j] for j in rim if keep[j]}
    x2,d2,newrim = geometry(coords[keep])
    rebuilt = graph(x2,d2,3)
    small = data[:,keep]
    pairs2 = [(j,s) for j,s in tasks(small,newrim) if np.ptp(small[j])>0 and ids[s] not in rim]
    vals = dict(zip(pairs,ref))
    truth = np.array([vals[j,ids[s]] for j,s in pairs2])
    full = labels(rebuilt,newrim,small,pairs2)
    reverse = (truth==0)&(full==1)
    print('shared',len(pairs2),'reversals',reverse.sum())
    print("reversed fields and sources",len({j for (j,s),z in zip(pairs2,reverse) if z}),
          len({s for (j,s),z in zip(pairs2,reverse) if z}))
    for name,adj in [('induced',induced),('rebuilt',rebuilt)]:
        for boundary,ends in [('original',oldrim),('rebuilt',newrim)]:
            y = labels(adj,ends,small,pairs2)
            print(name,boundary,'connected',y.sum(),'reversals connected',y[reverse].sum())
            if name=='induced' and boundary=='original':
                np.testing.assert_array_equal(y,truth==1)


if __name__=='__main__':
    run(*load(sys.argv[1] if len(sys.argv)>1 else None))
