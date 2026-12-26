"""Exploratory common-completion check for many starts sharing one label field."""
from .repair import matrix, lists, graph, geometry, reachable, load, ConvexHull
import numpy as np
import sys


def project(lower, guess, upper):
    """Nearest feasible binary answer, independently for each query."""
    if np.any(lower & ~upper):
        raise ValueError('inconsistent reachability bounds')
    return lower | (guess & upper)


def completion(g, targets, live, hidden, yes, no):
    """Return a feasible full Boolean field or None. Starts must be retained live."""
    if np.any(live & hidden) or np.any((yes | no) & ~live):
        raise ValueError('invalid retained/hidden sets')
    adj = lists(g)
    forbidden = reachable(adj,set(np.flatnonzero(no)),live[None])[0]
    allowed = live | (hidden & ~g[forbidden].any(axis=0))
    got = reachable(adj,targets,allowed[None])[0]
    if (no & got).any() or (yes & ~got).any():
        return None
    return allowed


def audit(areas):
    rng = np.random.default_rng(1372101)
    out = {key:np.zeros(5,int) for key in ('random','cluster')}
    for _,rows in sorted(areas.items()):
        x,d,rim = geometry(np.array([r[1] for r in rows]))
        adj = graph(x,d,3)
        g = matrix(adj)
        n = len(g)
        size = min(int(n*.30),n-6)
        flags = np.array([r[2] for r in rows]).T
        truth = reachable(adj,rim,flags)
        for mode in out:
            for _ in range(100):
                drop = (rng.choice(n,size,replace=False) if mode=='random' else
                        np.argsort(d[rng.integers(n)],kind='stable')[:size])
                keep = ~np.isin(np.arange(n),drop)
                ids = np.flatnonzero(keep)
                targets = set(np.flatnonzero(np.isin(ids,list(rim))))
                eligible = flags & keep
                eligible[:,ids[list(targets|set(ConvexHull(x[keep]).vertices))]] = False
                low = reachable(adj,rim,flags & keep)
                high = reachable(adj,rim,flags | ~keep)
                guess = np.zeros_like(flags)
                guess[:,keep] = reachable(graph(x[keep],d[keep][:,keep],3),targets,flags[:,keep])
                corrected = project(low,guess,high)
                for e,p,a,b,y in zip(eligible,flags & keep,guess,corrected,truth):
                    if not e.any():
                        continue
                    def fails(v):
                        return completion(g,rim,p,~keep,e & v,e & ~v) is None
                    assert not fails(y)
                    out[mode] += [1,fails(a),fails(b),e.sum(),(e & (b!=y)).sum()]
    print('mask nonempty_fields infeasible_rebuild infeasible_projection queries projected_errors')
    for key,val in out.items():
        print(key,*val)


if __name__=='__main__':
    audit(load(sys.argv[1] if len(sys.argv)>1 else None))
