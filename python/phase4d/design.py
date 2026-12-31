"""Exact verification budgets. Intended for small hidden sets."""
from functools import lru_cache

from phase4c.hierarchy import orders, reach, subsets


class Design:
    """Use phase4c.hierarchy.network to build the immutable undirected graph."""

    def __init__(self, adj, p, d, targets, q, k=2):
        self.adj = adj
        self.p, self.d, self.t, self.q = map(frozenset, (p, d, targets, q))
        if (self.p & self.d or not self.q <= self.p or
                not (self.p | self.d | self.t) <= set(range(len(adj)))):
            raise ValueError("invalid roles")
        if not isinstance(k, int) or k < 1:
            raise ValueError("check order must be positive")
        self.k = k
        # Per-instance memo tables. Observed closed sites are implicit.
        self.safe = lru_cache(None)(self._safe)
        self.value = lru_cache(None)(self._value)

    def _safe(self, goal, opened, left):
        if goal not in ('now', 'durable', 'truth'):
            raise ValueError("unknown goal")
        p = self.p | opened
        low = reach(self.adj, self.t, p)
        high = reach(self.adj, self.t, p | left)
        variable = self.q & (high - low)
        if goal == 'truth':
            return not variable
        # At order >= 2 duplicate queries agree within a known-open component.
        # Fixed answers and duplicates stay fixed/equal under later observations.
        reps = set()
        while variable:
            v = min(variable)
            reps.add(v)
            variable -= (reach(self.adj, [v], p) if self.k >= 2 else {v})
        if len(reps) <= self.k or (self.k >= 2 and len(left) < self.k):
            return True
        if orders(self.adj, p, left, self.t, reps)[1] > self.k:
            return False
        if goal == 'now':
            return True
        return all(self.safe(goal, opened | x, left - {i})
                   for i in sorted(left) for x in (frozenset(), frozenset({i})))

    def _value(self, goal, opened, left):
        if self.safe(goal, opened, left):
            return 0, None
        return min((1 + max(self.value(goal, opened, left - {i})[0],
                            self.value(goal, opened | {i}, left - {i})[0]), i)
                   for i in sorted(left))

    def adaptive(self, goal):
        """Worst-case budget and policy tree (site, closed, open), None to stop."""
        def tree(opened, left):
            _, i = self.value(goal, opened, left)
            if i is None:
                return None
            return (i, tree(opened, left - {i}), tree(opened | {i}, left - {i}))
        return self.value(goal, frozenset(), self.d)[0], tree(frozenset(), self.d)

    def pivotal(self):
        """Sites whose single flip changes the answer vector somewhere."""
        answer = {x: self.q & reach(self.adj, self.t, self.p | x)
                  for x in subsets(self.d)}
        return tuple(i for i in sorted(self.d)
                     if any(answer[x] != answer[x | {i}] for x in answer if i not in x))

    def threats(self):
        """Inclusion-minimal residual hidden sets admitting a pair/order failure."""
        edges = []
        for left in subsets(self.d):
            if any(e <= left for e in edges):
                continue
            if any(not self.safe('now', x, left) for x in subsets(self.d - left)):
                edges.append(left)
        return tuple(edges)

    def fixed(self, goal):
        """Return a smallest batch, breaking ties lexicographically."""
        if goal == 'truth':
            return self.pivotal()
        edges = self.threats() if goal == 'durable' else None
        for batch in subsets(self.d):
            if edges is None:
                ok = all(self.safe(goal, x, self.d - batch) for x in subsets(batch))
            else:
                ok = all(batch & e for e in edges)
            if ok:
                return tuple(sorted(batch))
        raise RuntimeError("revealing all sites must suffice")
