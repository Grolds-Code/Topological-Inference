"""Independent replay of the four-per-bank example for pair checks."""
from functools import lru_cache
from itertools import combinations
from .examples import switch
from .check import explicit, choices


def main():
    z = switch(4)
    data = explicit(z)
    # Bucket each world under all partial observations consistent with it.
    families = {}
    for remaining in choices(z.d):
        left = frozenset(remaining)
        for world, answer in data.items():
            families.setdefault((world-left, left), set()).add(answer)

    @lru_cache(None)
    def valid(x, d, goal):
        f = families[x, d]
        if goal == 'truth':
            return len(f) == 1
        # Phase 4B: pair sufficiency iff closed under intersections.
        if any(a & b not in f for a, b in combinations(f, 2)):
            return False
        return goal == 'now' or all(valid(x | y, d-{i}, goal)
                                     for i in d for y in (set_empty, frozenset({i})))

    @lru_cache(None)
    def within(x, d, goal, budget):
        if valid(x, d, goal):
            return True
        return budget > 0 and any(within(x, d-{i}, goal, budget-1) and
                                  within(x | {i}, d-{i}, goal, budget-1) for i in d)

    set_empty = frozenset()
    print('worlds', len(data), 'partial_observations', len(families))
    for goal in ('now', 'durable', 'truth'):
        batch = next(b for b in choices(z.d)
                     if all(valid(frozenset(x), z.d.difference(b), goal) for x in choices(b)))
        if z.fixed(goal) != batch:
            raise AssertionError((goal, batch))
        depth, tree = z.adaptive(goal)
        if within(set_empty, z.d, goal, depth-1):
            raise AssertionError(('shorter policy', goal))
        for world in data:
            policy, left = tree, z.d
            while policy is not None:
                i, no, yes = policy
                if i not in left:
                    raise AssertionError(i)
                left = left - {i}
                policy = yes if i in world else no
            if len(z.d-left) > depth or not valid(world-left, left, goal):
                raise AssertionError((goal, world))
        print(goal, 'fixed', batch, 'adaptive_depth', depth, 'first', tree[0])


if __name__ == '__main__':
    main()
