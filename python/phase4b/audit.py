"""Independent finite falsification search. Run python -m phase4b.audit.

No use of the project's reachability, graph catalogue or obstruction code.
Graph edges occupy triangular positions. Vertex subsets use ordinary masks.
"""
from array import array
from functools import lru_cache
from itertools import combinations
from math import comb


def edge(i, j):
    i, j = sorted((i, j))
    return 1 << (j*(j-1)//2 + i)


def catalogue(n):
    """Orbits under adjacent transpositions, which generate every relabelling."""
    size = 1 << comb(n, 2)
    ids = array('i', [-1])*size
    # A transposition exchanges the incident edge bits in pairs.
    swaps = []
    for i in range(n-1):
        groups = {}
        for j in range(n):
            if j not in (i, i+1):
                a, b = edge(i, j), edge(i+1, j)
                shift = b.bit_length()-a.bit_length()
                groups[shift] = groups.get(shift, 0) | a
        swaps.append(tuple(groups.items()))
    reps = []
    for g in range(size):
        if ids[g] >= 0:
            continue
        k = len(reps)
        reps.append(g)
        ids[g] = k
        stack = [g]
        while stack:
            x = stack.pop()
            for pairs in swaps:
                y = x
                for shift, mask in pairs:
                    delta = (x ^ (x >> shift)) & mask
                    y ^= delta | (delta << shift)
                if ids[y] < 0:
                    ids[y] = k
                    stack.append(y)
                elif ids[y] != k:
                    raise AssertionError((x, y))
    return ids, reps


def induced(graph, vertices):
    return sum(edge(a, b) for a, b in combinations(range(len(vertices)), 2)
               if graph & edge(vertices[a], vertices[b]))


def parts(n, graph):
    """Partition every open set by merging blocks along each present edge."""
    links = [(1 << i, 1 << j) for i, j in combinations(range(n), 2)
             if graph & edge(i, j)]
    out = []
    for mask in range(1 << n):
        blocks = {1 << i for i in range(n) if mask >> i & 1}
        for u, v in links:
            if mask & u and mask & v:
                a = next(c for c in blocks if c & u)
                b = next(c for c in blocks if c & v)
                blocks.difference_update((a, b))
                blocks.add(a | b)
        out.append(tuple(sorted(blocks)))
    return out


def subsets(mask):
    x = mask
    while x:
        yield x
        x = (x-1) & mask
    yield 0


@lru_cache(maxsize=32768)
def local_extras(q, family):
    """Explicitly join observed unary and binary projections."""
    singles = [1 << i for i in range(q.bit_length()) if q >> i & 1]
    scopes = singles + [i | j for i, j in combinations(singles, 2)]
    candidates = set(subsets(q)) - family
    for scope in scopes:
        seen = {w & scope for w in family}
        candidates = {a for a in candidates if a & scope in seen}
        if not candidates:
            break
    return frozenset(candidates)


def scan(n, g):
    """No fixed-closed sites here. One-deletion recurrence handles them."""
    rows = parts(n, g)
    full = (1 << n)-1
    failures = checked = 0
    for p, blocks in enumerate(rows):
        d = full ^ p
        if len(blocks) < 3 or d.bit_count() < 2:
            continue
        # One query per known-open component. All others duplicate answers.
        q = sum(c & -c for c in blocks)
        worlds = [tuple((c, c & q) for c in rows[p | x] if c & q)
                  for x in subsets(d)]
        for t in range(1 << n):
            if sum(not c & t for c in blocks) < 3:
                continue
            family = frozenset(sum(a for c, a in row if c & t) for row in worlds)
            checked += 1
            extra = local_extras(q, family)
            meet = any((a & b) not in family for a, b in combinations(family, 2))
            if bool(extra) != meet:
                raise AssertionError(('intersection', n, g, p, t, family, extra))
            if extra:
                failures |= 1
                if t.bit_count() == 1:
                    failures |= 2
                if not t & d:
                    failures |= 4
                if t.bit_count() == 1 and not t & d:
                    failures |= 8
    return failures, checked


def run(limit=7):
    if not 1 <= limit <= 7:
        raise ValueError('supported orders are 1 to 7')
    path = [(0, 1), (1, 2), (2, 3), (3, 4)]
    square = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (1, 4)]
    shapes = {5: [path, path+[(1, 3)]], 6: [square]}
    prev = None
    print('n labelled classes tested unsafe one_target retained_only one_retained')
    for n in range(1, limit+1):
        ids, reps = catalogue(n)
        forbidden = {ids[sum(edge(i, j) for i, j in links)]
                     for links in shapes.get(n, [])}
        flags, contains = [], []
        tested = 0
        for k, g in enumerate(reps):
            mask, count = scan(n, g)
            tested += count
            shape = k in forbidden
            if prev:
                old_ids, old_flags, old_shapes = prev
                for v in combinations(range(n), n-1):
                    sub = old_ids[induced(g, v)]
                    mask |= old_flags[sub]
                    shape |= old_shapes[sub]
            if bool(mask & 1) != shape:
                raise AssertionError(('obstruction', n, g, mask, shape))
            flags.append(mask)
            contains.append(shape)
        prev = ids, flags, contains
        print(n, len(ids), len(reps), tested,
              *(sum(bool(m & bit) for m in flags) for bit in (1, 2, 4, 8)),
              flush=True)


if __name__ == '__main__':
    run()
