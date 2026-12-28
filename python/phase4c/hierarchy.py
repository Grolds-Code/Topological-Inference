"""Exact small-instance orders and a fixed-k graph test. Vertices are integers."""
from itertools import combinations


def network(n, edges):
    if n < 0:
        raise ValueError("negative order")
    adj = [set() for _ in range(n)]
    for u, v in edges:
        if u == v or not (0 <= u < n and 0 <= v < n):
            raise ValueError("expected simple undirected edges on range(n)")
        adj[u].add(v)
        adj[v].add(u)
    return tuple(map(frozenset, adj))


def reach(adj, seeds, allowed):
    seen = set(seeds) & allowed
    todo = list(seen)
    while todo:
        for v in adj[todo.pop()]:
            if v in allowed and v not in seen:
                seen.add(v)
                todo.append(v)
    return seen


def subsets(items):
    items = sorted(items)
    for size in range(len(items)+1):
        yield from map(frozenset, combinations(items, size))


def orders(adj, p, d, targets, q):
    """Return (full order, partial order), using graphs built by network().

    Positive convention even for a free relation. Exponential in query count.
    """
    p, d, targets, q = map(frozenset, (p, d, targets, q))
    if p & d or not q <= p or not (p | d | targets) <= set(range(len(adj))):
        raise ValueError("invalid roles")
    low = reach(adj, targets, p) & q
    full = partial = 1
    # For each negative set, record the least number of its elements
    # needed to block each query. Immediate predecessors suffice.
    costs = {}
    for neg in subsets(q - low):
        region = reach(adj, neg, p)
        blocked = {x for v in region for x in adj[v] if x in d}
        possible = reach(adj, targets, p | (d - blocked))
        row = {}
        for s in q - neg - possible:
            row[s] = min([len(neg)] + [costs[neg - {j}].get(s, len(neg))
                                        for j in neg])
            partial = max(partial, row[s]+1)
        costs[neg] = row
        if row:
            full = max(full, 1 + min(row.values()))
    return full, partial


def obstruction(adj, k):
    """Return (connected core, leaves, corresponding gates) or None for k>=2."""
    if k < 2:
        raise ValueError("graph test requires k >= 2")
    vertices = set(range(len(adj)))
    if len(adj) < 2*k+1:
        return None
    for leaves in combinations(range(len(adj)), k):
        a = set(leaves)
        if any(adj[v] & a for v in leaves):
            continue
        boundary = set().union(*(adj[v] for v in leaves))
        remaining = vertices - a - boundary
        private = {v: next(iter(adj[v] & a)) for v in boundary
                   if len(adj[v] & a) == 1}
        while remaining:
            core = reach(adj, [min(remaining)], remaining)
            remaining -= core
            gates = {}
            for v in core:
                for x in adj[v]:
                    if x in private:
                        gates[private[x]] = x
            if len(gates) == k:
                return frozenset(core), leaves, tuple(gates[v] for v in leaves)
    return None


def tree_order(adj):
    """Least universally sufficient order >=2 on a connected tree."""
    vertices = set(range(len(adj)))
    if (not adj or sum(map(len, adj)) != 2*(len(adj)-1)
            or reach(adj, {0}, vertices) != vertices):
        raise ValueError("expected a nonempty tree")
    inner = {v for v in vertices if len(adj[v]) >= 2}
    if len(inner) < 3:
        return 2
    return 1 + sum(len(adj[v] & inner) == 1 for v in inner)
