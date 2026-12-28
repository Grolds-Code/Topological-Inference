"""Exploratory addendum. Compare pruning with the general test on trees."""
from itertools import combinations

from phase4b.audit import catalogue, parts
from .hierarchy import network, obstruction, tree_order
from .verify import graph


def check(adj):
    expected = tree_order(adj)
    for k in range(2, (len(adj)-1)//2 + 2):
        if (obstruction(adj, k) is not None) != (k < expected):
            raise AssertionError((adj, k, expected))
    return expected


def bridge(k, length):
    links = [(i, i+1) for i in range(length)]
    n = length+1
    for j in range(k):
        links.extend([(0 if j < 2 else length, n), (n, n+1)])
        n += 2
    return network(n, links)


def main():
    tested = 0
    for n in range(1, 8):
        for g in catalogue(n)[1]:
            if g.bit_count() == n-1 and len(parts(n, g)[-1]) == 1:
                check(graph(n, g))
                tested += 1
    print('tree classes through order seven', tested)
    cases = 0
    for k in (4, 5):
        for length in range(1, 7):
            adj = bridge(k, length)
            if check(adj) != k+1:
                raise AssertionError((k, length))
            links = [(i, j) for i, j in combinations(range(len(adj)), 2) if j in adj[i]]
            for x in range(len(adj)):
                trimmed = network(len(adj), [(i, j) for i, j in links if x not in (i, j)])
                if obstruction(trimmed, k):
                    raise AssertionError((k, length, x))
                cases += 1
    print('bridge trees', 12, 'vertex deletions', cases)


if __name__ == '__main__':
    main()
