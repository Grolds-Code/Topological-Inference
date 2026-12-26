"""Independent 3-neighbour replay using Kruskal and connected components."""
import sys
from scipy.sparse.csgraph import connected_components
from .study import ROOT,load,np,geometry,ConvexHull,csv


def links(d):
    n = len(d)
    a = np.zeros((n,n),bool)
    for i in range(n):
        ids = sorted((j for j in range(n) if j!=i),key=lambda j:d[i,j])
        a[i,ids[:3]] = True
    parent = np.arange(n)
    for _,i,j in sorted((d[i,j],i,j) for i,j in zip(*np.triu_indices(n,1))):
        if parent[i]!=parent[j]:
            a[i,j] = True
            parent[parent==parent[i]] = parent[j]
    return a|a.T


def reach(a,passable,rim):
    _,labels = connected_components(a & passable[:,None] & passable[None,:],directed=False)
    return passable & np.isin(labels,labels[passable&rim])


def check(folder):
    areas = load(folder)
    rng = np.random.default_rng(1372101)
    with (ROOT/'counts.csv').open() as f:
        reader = csv.reader(f)
        next(reader)
        expected = {(r[0],r[1]):np.array(r[4:],int) for r in reader if r[2:4]==['3','all']}
    checked = 0
    for name,rows in sorted(areas.items()):
        n = len(rows)
        x,d,boundary = geometry(np.array([r[1] for r in rows]))
        full = links(d)
        hull = np.isin(np.arange(n),list(boundary))
        size = min(int(n*.3),n-6)
        for mode in ('random','cluster'):
            total = np.zeros(8,int)
            for _ in range(100):
                drop = (rng.choice(n,size,replace=False) if mode=='random' else
                        np.argsort(d[rng.integers(n)],kind='stable')[:size])
                keep = ~np.isin(np.arange(n),drop)
                reduced = links(d[keep][:,keep])
                old = hull[keep]
                new = np.isin(np.arange(keep.sum()),ConvexHull(x[keep]).vertices)
                seen = 0
                for f in np.array([r[2] for r in rows]).T:
                    start = f[keep]&~(old|new)
                    possible = reach(full,f|~keep,hull)[keep]
                    certain = reach(full,f&keep,hull)[keep]
                    after = reach(reduced,f[keep],old)
                    changed = reach(reduced,f[keep],new)
                    counts = [s.sum() for s in [start,start&~possible,start&~possible&after,
                              start&~possible&changed,start&certain,start&certain&~after,start&certain&~changed]]
                    total[:7] += counts
                    seen += counts[2]
                total[7] += int(seen>0)
                checked += 1
            np.testing.assert_array_equal(total,expected[name,mode],err_msg=name+mode)
    print('matched mask runs and county-mode rows',checked,len(expected))


if __name__=='__main__':
    check(sys.argv[1] if len(sys.argv)>1 else None)
