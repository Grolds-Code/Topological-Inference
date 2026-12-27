"""Reproduce the Phase 3O fields and evaluate exact repairs."""
import csv
from pathlib import Path
import sys
import numpy as np
from scipy.spatial import ConvexHull
from phase3n.study import FLAGS, geometry, graph, load, reachable
from phase3o.repair import matrix
from .solve import nearest, check

ROOT = Path(__file__).parent
HEADER = ('county mask draw schedule queries ambiguous projected_errors edits optima '
          'fixed introduced final_errors best_errors worst_errors').split()


def audit(areas):
    rng = np.random.default_rng(1372101)
    for county, rows in sorted(areas.items()):
        x, d, rim = geometry(np.array([r[1] for r in rows]))
        adj = graph(x, d, 3)
        g = matrix(adj)
        n = len(g)
        size = min(int(n*.30), n-6)
        flags = np.array([r[2] for r in rows]).T
        for mode in ('random', 'cluster'):
            for draw in range(100):
                drop = (rng.choice(n, size, replace=False) if mode=='random' else
                        np.argsort(d[rng.integers(n)], kind='stable')[:size])
                keep = ~np.isin(np.arange(n), drop)
                ids = np.flatnonzero(keep)
                targets = set(np.flatnonzero(np.isin(ids, list(rim))))
                live = flags & keep
                eligible = live.copy()
                eligible[:, ids[list(targets | set(ConvexHull(x[keep]).vertices))]] = False
                guess = np.zeros_like(flags)
                guess[:, keep] = reachable(graph(x[keep], d[keep][:, keep], 3),
                                            targets, live[:, keep])
                for j, e in enumerate(eligible):
                    if not e.any():
                        continue
                    q, amb, opts = nearest(g, rim, live[j], ~keep, e, guess[j])
                    chosen = opts[0]
                    for v in opts:
                        check(g, rim, live[j], ~keep, e, v)
                    truth = reachable(adj, rim, flags[[j]])[0] & e
                    before = q ^ truth
                    after = chosen ^ truth
                    loss = [(v ^ truth).sum() for v in opts]
                    yield [county, mode, draw, FLAGS[j], e.sum(), amb.sum(), before.sum(),
                           (q ^ chosen).sum(), len(opts), (before & ~after).sum(),
                           (~before & after).sum(), after.sum(), min(loss), max(loss)]


def report(rows):
    for mode in ('random', 'cluster'):
        a = np.array([r[4:] for r in rows if r[1]==mode], dtype=int)
        print(mode, 'fields', len(a), 'ambiguous_fields', (a[:,1]>0).sum(),
              'incompatible', (a[:,3]>0).sum(), 'tied_optima', (a[:,4]>1).sum())
        for name, value in zip(HEADER[4:], a.sum(0)):
            if name != 'optima':
                print(name, value)
        changed = a[a[:,3]>0]
        print('affected queries, errors before and after', *changed[:,[0,2,7]].sum(0))
        print('improved unchanged worsened', *[sum(np.sign(changed[:,7]-changed[:,2])==i)
                                              for i in (-1,0,1)])
        print('edits per affected field', np.unique(changed[:,3], return_counts=True))


if __name__ == '__main__':
    rows = list(audit(load(sys.argv[1] if len(sys.argv)>1 else None)))
    with (ROOT/'affected.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(HEADER)
        writer.writerows(r for r in rows if r[7])
    report(rows)
