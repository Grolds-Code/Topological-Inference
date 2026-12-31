"""Exact pointwise reachability bounds with one report error and optional edge error.

Use symmetric, loop-free bitset rows from phase4b.boundary.encode. All sets are
integer masks. A report is (single-site bit, binary reading).
"""
from functools import lru_cache
from phase3q.policies import singles


def idx(v):
    return v.bit_length()-1


def flood(g, starts, allowed):
    seen = todo = starts & allowed
    while todo:
        v = todo & -todo
        new = g[idx(v)] & allowed & ~seen
        todo = (todo ^ v) | new
        seen |= new
    return seen


def survive_deletion(g, targets, live):
    """Bridge test rooted at a virtual target. Virtual links are protected."""
    root = 1 << len(g)
    seen, low = {}, {}
    lost = 0

    def visit(v, parent):
        nonlocal lost
        seen[v] = low[v] = len(seen)
        subtree = v
        row = (targets & live if v == root else
               (g[idx(v)] & live) | (root if targets & v else 0))
        for w in singles(row & ~parent):
            if w in seen:
                low[v] = min(low[v], seen[w])
            else:
                below = visit(w, v)
                subtree |= below
                low[v] = min(low[v], low[w])
                if v != root and low[w] > seen[v]:
                    lost |= below
        return subtree

    return visit(root, 0) & ~(lost | root)


class Certificates:
    def __init__(self, graph, targets, known, hidden, queries):
        self.g = tuple(graph)
        self.t, self.p, self.d, self.q = targets, known, hidden, queries
        all_sites = (1 << len(graph))-1
        if (known & hidden or queries & ~known or
                (targets | known | hidden) & ~all_sites):
            raise ValueError('invalid roles')
        self.two = []
        for i,row in enumerate(graph):
            if row & ~all_sites or row & (1 << i):
                raise ValueError('invalid neighbourhood')
            near = 0
            for w in singles(row):
                if not graph[idx(w)] & (1 << i):
                    raise ValueError('undirected graph required')
                near |= graph[idx(w)]
            self.two.append(near & ~(row | (1 << i)))
        self.exact = lru_cache(4096)(lambda live: flood(self.g,self.t,live) & self.q)
        self.lower = lru_cache(4096)(lambda live: survive_deletion(self.g,self.t,live) & self.q)
        self.upper = lru_cache(4096)(self._add)

    def _add(self, live, unrestricted):
        connected = flood(self.g, self.t, live)
        if unrestricted:
            return self.q if connected else 0
        seeds = connected
        for v in singles(connected):
            seeds |= self.two[idx(v)]
        # Union over individual possible additions. Flood through original edges.
        return flood(self.g,seeds,live) & self.q

    def bounds(self, reports, mode='labels'):
        """Return (certain yes, possible yes). A query outside possible is no."""
        if mode not in ('labels','local','any'):
            raise ValueError('unknown edge model')
        counts = {}
        for v, b in reports:
            if v <= 0 or v & (v-1) or not v & self.d or b not in (0,1):
                raise ValueError('invalid reading')
            counts.setdefault(v,[0,0])[int(b)] += 1
        spent = sum(min(a,b) for a,b in counts.values())
        if spent > 1:
            raise ValueError('no compatible world within one error')
        yes = sum(v for v,(a,b) in counts.items() if b>a)
        no = sum(v for v,(a,b) in counts.items() if a>b)
        singles_seen = 0 if spent else sum(v for v,(a,b) in counts.items() if a+b == 1)
        lower = self.exact if mode=='labels' else self.lower
        upper = self.exact if mode=='labels' else lambda live: self.upper(live, mode=='any')
        lo_live = self.p | yes
        hi_live = self.p | (self.d & ~no)
        lo, hi = lower(lo_live), upper(hi_live)
        for v in singles(singles_seen & yes):
            lo &= lower(lo_live ^ v)
        for v in singles(singles_seen & no):
            hi |= upper(hi_live | v)
        return lo, hi
