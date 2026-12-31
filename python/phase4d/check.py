"""Reference by explicit worlds and bounded-depth feasibility, independent of orders()."""
from functools import lru_cache
from itertools import combinations, product
from random import Random

from phase4b.audit import catalogue, edge
from phase4c.hierarchy import network
from .design import Design
from .examples import star, switch


def choices(items):
    for r in range(len(items)+1):
        yield from combinations(sorted(items), r)


@lru_cache(maxsize=16384)
def passes(q, family, k):
    if len(q) <= k or len(family) == 1:
        return True
    # Every inclusion-minimal missing pattern must have size <= k.
    seen = {}
    for scope in choices(q):
        mask = sum(1 << i for i in scope)
        seen[mask] = {w & mask for w in family}
        if len(scope) <= k:
            continue
        for yes in choices(scope):
            y = sum(1 << i for i in yes)
            if y not in seen[mask] and all((y & (mask ^ (1 << i))) in
                                            seen[mask ^ (1 << i)] for i in scope):
                return False
    return True


def explicit(z):
    # Merge components in each possible world, without graph floods.
    out = {}
    for opened in choices(z.d):
        active = z.p.union(opened)
        blocks = {i: {i} for i in active}
        for i in active:
            for j in z.adj[i] & active:
                joint = blocks[i] | blocks[j]
                for v in joint:
                    blocks[v] = joint
        out[frozenset(opened)] = sum(1 << i for i in z.q if blocks[i] & z.t)
    return out


def check(z):
    data = explicit(z)
    q = tuple(sorted(z.q))

    @lru_cache(None)
    def accepts(goal, ones, unknown):
        fam = frozenset(y for w, y in data.items() if w - unknown == ones)
        if goal == 'truth':
            return len(fam) == 1
        if goal == 'now':
            return passes(q, fam, z.k)
        return all(accepts('now', ones.union(x), unknown.difference(extra))
                   for extra in choices(unknown) for x in choices(extra))

    @lru_cache(None)
    def possible(goal, ones, unknown, depth):
        if accepts(goal, ones, unknown):
            return True
        return depth > 0 and any(
            possible(goal, ones, unknown - {i}, depth-1) and
            possible(goal, ones | {i}, unknown - {i}, depth-1) for i in unknown)

    for goal in ('now', 'durable', 'truth'):
        fixed = z.fixed(goal)
        depth, tree = z.adaptive(goal)
        reference = next(b for b in choices(z.d)
                         if all(accepts(goal, frozenset(x), z.d.difference(b))
                                for x in choices(b)))
        if fixed != reference or (depth > 0 and possible(goal, frozenset(), z.d, depth-1)):
            raise AssertionError((z.adj, goal, fixed, reference, depth))
        worst = 0
        for w in data:
            node = tree
            remaining = z.d
            while node is not None:
                i, closed, opened = node
                if i not in remaining:
                    raise AssertionError(('bad probe', node))
                remaining = remaining - {i}
                node = opened if i in w else closed
            if not accepts(goal, w - remaining, remaining):
                raise AssertionError(('invalid stop', goal, w))
            worst = max(worst, len(z.d)-len(remaining))
        if worst != depth:
            raise AssertionError(('depth', worst, depth))
    return int(not accepts('now', frozenset(), z.d)), int(not accepts('durable', frozenset(), z.d))


def exhaustive():
    for n in range(1, 5):
        for g in catalogue(n)[1]:
            adj = network(n, [(i,j) for i,j in combinations(range(n), 2) if g & edge(i,j)])
            for roles in product(range(4), repeat=n):
                d, p, q = [{i for i in range(n) if roles[i] == j} for j in (1,2,3)]
                for t in choices(range(n)):
                    yield Design(adj, p | q, d, t, q)


def random_cases():
    rng = Random(43129)
    for _ in range(1000):
        n = rng.randint(5, 10)
        density = rng.uniform(.12, .55)
        adj = network(n, [(i,j) for i,j in combinations(range(n), 2) if rng.random() < density])
        vertices = list(range(n))
        rng.shuffle(vertices)
        h = rng.randint(2, min(5, n-3))
        d = set(vertices[:h])
        p = set(vertices[h:rng.randint(h+3, n)])
        q = set(rng.sample(sorted(p), rng.randint(3, min(5, len(p)))))
        t = {i for i in range(n) if rng.random() < .3}
        yield Design(adj, p, d, t, q)


def main():
    print('group cases insufficient_at_start insufficient_after_possible_update')
    structured = [f(m, k=k) for f in (star, switch, lambda m,k: star(m, True, k))
                  for m in (2, 3) for k in (2, 3)]
    for name, cases in [('exhaustive', exhaustive()), ('seeded', random_cases()),
                        ('structured', structured)]:
        results = [check(z) for z in cases]
        print(name, len(results), *(sum(a) for a in zip(*results)), flush=True)


if __name__ == '__main__':
    main()
