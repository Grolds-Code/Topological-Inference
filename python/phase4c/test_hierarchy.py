"""Literal projections versus the graph algorithm and sharp examples."""
import random
import unittest
from itertools import combinations, product

from phase4b.audit import catalogue, edge, parts, subsets
from .hierarchy import network, obstruction, orders
from .verify import graph, literal, validate, worlds


def ids(mask):
    return {i for i in range(mask.bit_length()) if mask >> i & 1}


def compare(n, g, adj, rows, p, d, q, t):
    exact = literal(q, worlds(rows, p, d, t, q))
    actual = orders(adj, ids(p), ids(d), ids(t), ids(q))
    if exact != actual:
        raise AssertionError((n, g, p, d, q, t, exact, actual))


class Hierarchy(unittest.TestCase):
    def test_exhaustive(self):
        count = 0
        for n in range(1, 5):
            for g in catalogue(n)[1]:
                adj, rows = graph(n, g), parts(n, g)
                for roles in product(range(4), repeat=n):
                    d, known, q = [sum(1 << i for i, role in enumerate(roles)
                                       if role == j) for j in (1, 2, 3)]
                    for t in range(1 << n):
                        compare(n, g, adj, rows, known | q, d, q, t)
                        count += 1
        self.assertEqual(count, 8+128+2048+45056)

    def test_seeded(self):
        rng = random.Random(42029)
        for _ in range(1000):
            n = rng.randint(5, 10)
            density = rng.uniform(.12, .65)
            g = sum(edge(i, j) for i, j in combinations(range(n), 2)
                    if rng.random() < density)
            p, t = rng.randrange(1 << n), rng.randrange(1 << n)
            d = rng.randrange(1 << n) & ~p
            q = rng.choice([p, p & rng.randrange(1 << n)])
            rows, adj = parts(n, g), graph(n, g)
            compare(n, g, adj, rows, p, d, q, t)
            for k in (2, 3, 4):
                w = obstruction(adj, k)
                if w:
                    validate(rows, w, k)

    def test_separation(self):
        for r in range(2, 8):
            # Hidden targets 0..r-1, observed copies and prefix ORs.
            d = set(range(r))
            copies = set(range(r, 2*r))
            p = set(range(r, 3*r-1))
            links = [(i, i+r) for i in d]
            links += [(i, 2*r+j-2) for j in range(2, r+1) for i in range(j)]
            adj = network(3*r-1, links)
            self.assertEqual(orders(adj, p, d, d, p), (3, r+1))
            self.assertEqual(orders(adj, p, d, d, copies | {3*r-2}), (r+1, r+1))
            if r <= 5:
                fam = frozenset(sum(1 << (i-r) for i in p if adj[i] & ids(x))
                                for x in range(1 << r))
                self.assertEqual(literal((1 << len(p))-1, fam), (3, r+1))

    def test_arbitrary_order(self):
        for k in range(2, 9):
            links = [(i, j) for i in range(1, k+1) for j in (0, k+i)]
            adj = network(2*k+1, links)
            d = set(range(1, k+1))
            p = set(range(2*k+1)) - d
            self.assertEqual(orders(adj, p, d, d, p), (k+1, k+1))
            self.assertIsNotNone(obstruction(adj, k))
            self.assertIsNone(obstruction(adj, k+1))

    def test_degenerate(self):
        self.assertEqual(orders((), set(), set(), set(), set()), (1, 1))
        with self.assertRaises(ValueError):
            obstruction((), 1)
        with self.assertRaises(ValueError):
            orders((frozenset(),), {0}, {0}, set(), {0})


if __name__ == '__main__':
    unittest.main()
