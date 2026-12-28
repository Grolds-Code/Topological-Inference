"""Exhaustive graph comparison against open-world projections."""
from functools import lru_cache
from itertools import combinations

from phase4b.audit import catalogue, edge, induced, parts, subsets
from .hierarchy import network, obstruction


def graph(n, g):
    return network(n, ((i, j) for i, j in combinations(range(n), 2)
                       if g & edge(i, j)))


def worlds(rows, p, d, t, q):
    return frozenset(sum(c & q for c in rows[p | x] if c & t)
                     for x in subsets(d))


@lru_cache(maxsize=65536)
def literal(q, family):
    """Compare every pattern on every scope against projected worlds."""
    full = partial = 1
    missing = {}
    for scope in reversed(list(subsets(q))):
        seen = {w & scope for w in family}
        absent = {}
        for a in subsets(scope):
            if a in seen:
                continue
            cost = scope.bit_count()
            left = scope
            while left:
                bit = left & -left
                left ^= bit
                smaller = scope ^ bit
                cost = min(cost, missing[smaller].get(a & smaller, cost))
            absent[a] = cost
            partial = max(partial, cost)
            if scope == q:
                full = max(full, cost)
        missing[scope] = absent
    return full, partial


def scan(n, g, rows):
    full = (1 << n)-1
    best = 2  # only testing orders >= 2
    checks = 0
    for p, blocks in enumerate(rows):
        d = full ^ p
        if len(blocks) < 3 or d.bit_count() < 2:
            continue
        q = sum(c & -c for c in blocks)
        for t in range(1 << n):
            if sum(not c & t for c in blocks) < 3:
                continue
            checks += 1
            best = max(best, literal(q, worlds(rows, p, d, t, q))[1])
    return best, checks


def validate(rows, witness, k):
    core, leaves, gates = witness
    s = 1 << min(core)
    q = s | sum(1 << v for v in leaves)
    p = q | sum(1 << v for v in core)
    d = sum(1 << v for v in gates)
    family = worlds(rows, p, d, d, q)
    if s in family or any(not any((a ^ s) & scope == 0 for a in family)
                          for scope in subsets(q) if scope != q):
        raise AssertionError((k, witness, family))


def main():
    print('n classes partitions_with_targets fail_pairs fail_triples')
    prev = None
    for n in range(1, 8):
        ids, reps = catalogue(n)
        values = []
        total = 0
        for g in reps:
            adj, rows = graph(n, g), parts(n, g)
            order, count = scan(n, g, rows)
            total += count
            if prev:
                labels, old = prev
                for vs in combinations(range(n), n-1):
                    order = max(order, old[labels[induced(g, vs)]])
            values.append(order)
            for k in (2, 3):
                witness = obstruction(adj, k)
                if (order > k) != (witness is not None):
                    raise AssertionError((n, g, order, k, witness))
                if witness:
                    validate(rows, witness, k)
        prev = ids, values
        pairs = sum(x > 2 for x in values)
        if pairs != (0, 0, 0, 0, 0, 2, 36, 557)[n]:
            raise AssertionError((n, pairs))
        print(n, len(values), total, pairs, sum(x > 3 for x in values), flush=True)


if __name__ == '__main__':
    main()
