"""Ward observations across all four schedules, with shared budget."""
import csv
from pathlib import Path
import sys
import numpy as np
from scipy.spatial import ConvexHull
from phase3n.study import geometry, graph, load
from .policies import ambiguity, bits, flood_factory, geographic, ranking, singles, trace

ROOT = Path(__file__).parent
METHODS = ['random10','geographic','degree','fixed','adaptive']


def scenarios(areas):
    rng = np.random.default_rng(1372101)
    for county, rows in sorted(areas.items()):
        x,d,rim = geometry(np.array([r[1] for r in rows]))
        adj = graph(x,d,3)
        flood = flood_factory(adj,rim)
        degree = list(map(len,adj))
        n = len(rows)
        size = min(int(n*.30), n-6)
        truth = [bits(np.flatnonzero(row)) for row in np.array([r[2] for r in rows]).T]
        for mode in ('random','cluster'):
            for draw in range(100):
                drop = (rng.choice(n,size,replace=False) if mode=='random' else
                        np.argsort(d[rng.integers(n)],kind='stable')[:size])
                keep = ~np.isin(np.arange(n),drop)
                hidden = bits(drop)
                boundary = bits(rim) | bits(np.flatnonzero(keep)[ConvexHull(x[keep]).vertices])
                states = [(y & ~hidden, y & ~hidden & ~boundary) for y in truth]
                yield county,mode,draw,d,keep,flood,degree,states,hidden,truth


def run(areas):
    rng = np.random.default_rng(1372103)
    output = {}
    for county,mode,draw,d,keep,flood,degree,states,hidden,truth in scenarios(areas):
        ids = list(singles(hidden))
        key = (county,mode,len(ids))
        totals = output.setdefault(key,np.zeros((len(METHODS),7),dtype=int))
        count = sum(e.bit_count() for p,e in states)
        m = sum(ambiguity(flood,p,hidden,e) for p,e in states)
        totals[:,0] += count
        totals[:,1] += m
        if not m:
            continue
        def observe(x):
            return [bool(y & x) for y in truth]
        def play(order):
            return np.array(trace(flood, states, hidden, degree, observe, order))
        for _ in range(10):
            totals[0,2:] += play([ids[i] for i in rng.permutation(len(ids))])
        orders = [geographic(d,keep),
                  sorted(ids,key=lambda x:(-degree[x.bit_length()-1],x)),
                  ranking(flood,states,hidden,degree),None]
        for j,order in enumerate(orders,1):
            totals[j,2:] += 10*play(order)
        for (p,e),y in zip(states,truth):
            assert not ((flood(p) & ~flood(y) | flood(y) & ~flood(p|hidden)) & e)
    return output


def report(output):
    with (ROOT/'counties.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow('county mask hidden method queries ambiguous b1 b2 b3 b4 b5'.split())
        for key,a in output.items():
            for name,row in zip(METHODS,a):
                writer.writerow([*key,name,*row[:2],*(row[2:]/10)])
    for mode in ('random','cluster'):
        for cutoff in (-1,5):
            group = [a for (_,design,h),a in output.items() if mode==design and h>cutoff]
            a = np.array(group)
            totals = a.sum(0)
            print(mode,'hidden >',cutoff,'counties',len(group),'queries and ambiguous',*totals[0,:2])
            for name,row in zip(METHODS,totals):
                print(name,*(row[2:]/10))
            for i in range(4):
                delta = a[:,4,-1]-a[:,i,-1]
                print('adaptive vs',METHODS[i],'wins ties losses',*(sum(np.sign(delta)==v) for v in (1,0,-1)))


if __name__=='__main__':
    report(run(load(sys.argv[1] if len(sys.argv)>1 else None)))
