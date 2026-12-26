"""Exact upper and lower graphs on retained sites, plus hidden-label scoring."""
import csv
from itertools import combinations
from pathlib import Path
import sys
import numpy as np
from scipy.spatial import ConvexHull
from phase3n.study import geometry, graph, reachable, load

ROOT = Path(__file__).parent
RULES = ('induced','rebuilt','repaired')


def matrix(adj):
    m = np.zeros((len(adj),len(adj)),bool)
    for i,js in enumerate(adj):
        m[i,list(js)] = True
    return m


def lists(m):
    return tuple(tuple(map(int,np.flatnonzero(row))) for row in m)


def envelope(g,keep,rim):
    """Return induced graph, torso and expanded target set on retained indices."""
    ids = np.flatnonzero(keep)
    induced = g[keep][:,keep]
    torso = induced.copy()
    target = np.isin(ids,list(rim))
    unseen = set(np.flatnonzero(~keep))
    while unseen:
        group = {unseen.pop()}
        queue = list(group)
        for v in queue:
            seen = set(np.flatnonzero(g[v])) & unseen
            unseen -= seen
            group |= seen
            queue.extend(seen)
        attach = g[list(group)][:,keep].any(0)
        torso |= np.outer(attach,attach)
        if group & rim:
            target |= attach
    np.fill_diagonal(torso,False)
    return induced,torso,set(np.flatnonzero(target))


def minimal_paths(g,targets,start):
    """Enumerate inclusion-minimal live vertex sets. Exponential in general."""
    def visit(path):
        i = path[-1]
        if i in targets:
            yield frozenset(path)
            return
        for j in np.flatnonzero(g[i]):
            if j not in path and not g[j,list(path[:-1])].any():
                yield from visit(path+[int(j)])
    yield from visit([start])


def witness(a,ta,b,tb,start):
    """Return a label set refuting A implies B, or None for universal implication."""
    for path in minimal_paths(a,ta,start):
        mask = np.isin(np.arange(len(a)),list(path))
        if not reachable(lists(b),tb,mask[None])[0,start]:
            return path
    return None


def score(areas,reps=100):
    rng = np.random.default_rng(1372101)
    for county,rows in sorted(areas.items()):
        x,d,rim = geometry(np.array([r[1] for r in rows]))
        flags = np.array([r[2] for r in rows]).T
        adj = graph(x,d,3)
        g = matrix(adj)
        truth = reachable(adj,rim,flags)
        n = len(g)
        size = min(int(n*.30),n-6)
        for mode in ('random','cluster'):
            totals = np.zeros((3,11),int)
            for _ in range(reps):
                drop = (rng.choice(n,size,replace=False) if mode=='random' else
                        np.argsort(d[rng.integers(n)],kind='stable')[:size])
                keep = ~np.isin(np.arange(n),drop)
                ids = np.flatnonzero(keep)
                targets = set(np.flatnonzero(np.isin(ids,list(rim))))
                retained = flags[:,keep]
                eligible = retained.copy()
                eligible[:,list(targets|set(ConvexHull(x[keep]).vertices))] = False
                low,top,extra = envelope(g,keep,rim)
                h = matrix(graph(x[keep],d[keep][:,keep],3))
                repaired = low|(h&top)
                lo = reachable(lists(low),targets,retained)
                hi = reachable(lists(top),extra,retained)
                assert np.array_equal(hi,reachable(adj,rim,flags|~keep)[:,keep])
                assert np.array_equal(lo,reachable(adj,rim,flags&keep)[:,keep])
                y = truth[:,keep]
                old = reachable(lists(h),targets,retained)
                for j,m in enumerate((low,h,repaired)):
                    a = reachable(lists(m),targets,retained)
                    totals[j] += [eligible.sum(),(eligible&~hi).sum(),(eligible&lo).sum(),
                                  (eligible&~hi&a).sum(),(eligible&lo&~a).sum(),
                                  (eligible&~y&a).sum(),(eligible&y&~a).sum(),
                                  (eligible&hi&~lo&(a!=y)).sum(),(eligible&(old!=a)).sum(),
                                  (m&~h).sum()//2,(h&~m).sum()//2]
            for method,values in zip(RULES,totals):
                yield [county,mode,method,*values]


HEADER = 'county mask method queries impossible certain strict_gain strict_loss false_yes false_no ambiguous_errors changed added_edges removed_edges'.split()


def report(rows):
    print(*HEADER[1:])
    for mode in ('random','cluster'):
        for rule in RULES:
            a = np.array([r[3:] for r in rows if r[1:3]==[mode,rule]])
            print(mode,rule,*a.sum(0))


if __name__=='__main__':
    rows = list(score(load(sys.argv[1] if len(sys.argv)>1 else None)))
    with (ROOT/'audit.csv').open('w',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows([HEADER,*rows])
    report(rows)
