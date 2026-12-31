import unittest
from itertools import combinations
from math import comb

from phase4c.hierarchy import network, subsets
from .design import Design
from .examples import budgets, star, switch


def incidence(n, edges, k):
    gates = set(range(n))
    p = set(range(n, 2*n + len(edges)))
    links = [(i, n+i) for i in gates]
    links += [(i, 2*n+j) for j, e in enumerate(edges) for i in e]
    return Design(network(n+len(p), links), p, gates, gates, p, k)


class Tests(unittest.TestCase):
    def test_spare(self):
        z = star(2, True)
        self.assertEqual(z.fixed('now'), ())
        self.assertFalse(z.safe('now', frozenset(), frozenset({1, 2})))
        self.assertEqual(z.threats(), (frozenset({1, 2}),))
        self.assertEqual(z.fixed('durable'), (1,))

    def test_stars(self):
        for k in (2, 3):
            for m in range(2, 5):
                b = max(0, m-k+1)
                self.assertEqual(budgets(star(m, k=k)), ((b,b), (b,b), (m,m)))
                self.assertEqual(budgets(star(m, True, k)), ((0,0), (b,b), (m+1,m+1)))

    def test_switch(self):
        for m in range(2, 5):
            for k in (2, 3):
                z = switch(m, k)
                b = max(0, m-k+1)
                self.assertEqual(len(z.threats()), 2*comb(m,k))
                self.assertEqual(len(z.fixed('durable')), 2*b)
                self.assertEqual(z.adaptive('durable')[0], b+1 if b else 0)
                self.assertEqual(z.fixed('truth'), tuple(range(2*m+1)))

    def test_incidence(self):
        for k in (2, 3):
            n = 4
            options = tuple(combinations(range(n), k))
            for selected in subsets(range(len(options))):
                edges = [options[i] for i in sorted(selected)]
                z = incidence(n, edges, k)
                best = next(b for b in subsets(range(n)) if all(b.intersection(e) for e in edges))
                self.assertEqual(set(z.threats()), set(map(frozenset, edges)))
                for goal in ('now', 'durable'):
                    self.assertEqual(z.fixed(goal), tuple(sorted(best)))
                    self.assertEqual(z.adaptive(goal)[0], len(best))

    def test_contract(self):
        self.assertEqual(budgets(Design((), [], [], [], [])), ((0,0),)*3)
        with self.assertRaises(ValueError):
            Design((), [], [], [], [], 0)
        with self.assertRaises(ValueError):
            Design(network(1, []), [0], [0], [], [0])


if __name__ == '__main__':
    unittest.main()
