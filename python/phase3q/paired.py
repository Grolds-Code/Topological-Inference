"""Exploratory draw-level comparisons. Recompute selected states via set floods."""
import csv
import sys
import numpy as np
from phase3m.network import flood as flood_set
from phase3n.study import graph, geometry, load
from .policies import singles, ranking, trace
from .study import ROOT, scenarios


def run(areas):
    rng = np.random.default_rng(1372103)
    previous = None
    counts = {}
    for county,mode,draw,d,keep,flood,degree,states,hidden,truth in scenarios(areas):
        if county != previous:
            x,_,rim = geometry(np.array([r[1] for r in areas[county]]))
            adj = graph(x,d,3)
            previous = county
        ids = list(singles(hidden))
        out = counts.setdefault((county,mode),np.zeros((3,3),int))
        def unresolved(revealed):
            total = 0
            for (_,starts),y in zip(states,truth):
                u = hidden & ~revealed
                def reachable(p):
                    return flood_set(adj,rim,[bool(p & (1<<i)) for i in range(len(adj))])
                total += sum(bool(starts & (1<<int(i))) for i in reachable(y|u)-reachable(y & ~u))
            return total
        m = unresolved(0)
        if not m:
            continue
        def play(order):
            seen = []
            def reveal(x):
                seen.append(x)
                return [bool(y&x) for y in truth]
            gains = trace(flood,states,hidden,degree,reveal,order)
            if order is None:
                for k in (2,5):
                    assert gains[k-1] == m-unresolved(sum(seen[:k]))
            return gains
        uniform = sum(play([ids[i] for i in rng.permutation(len(ids))])[-1] for _ in range(10))
        fixed = play(ranking(flood,states,hidden,degree))[-1]
        a = play(None)
        for j,diff in enumerate((10*a[1]-uniform,10*a[4]-uniform,a[4]-fixed)):
            out[j,1-int(np.sign(diff))] += 1
    return counts


if __name__=='__main__':
    counts = run(load(sys.argv[1] if len(sys.argv)>1 else None))
    with (ROOT/'paired.csv').open('w',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['county','mask','comparison','wins','ties','losses'])
        for key,a in counts.items():
            for label,row in zip(('a2_random5','a5_random5','a5_fixed5'),a):
                w.writerow([*key,label,*row])
    for mode in ('random','cluster'):
        print(mode, sum(a for (_,m),a in counts.items() if m==mode))
