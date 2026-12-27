"""Brute force on worlds, independent of the graph-specific decision procedure."""
import unittest
from itertools import product, combinations
import numpy as np
from phase3o.test_repair import closure, hits
from .audit import classify
from .flow import distance


class Comparators(unittest.TestCase):
    def test_worlds(self):
        rng = np.random.default_rng(314150)
        for _ in range(300):
            n = int(rng.integers(4,10))
            m = np.triu(rng.random((n,n))<rng.uniform(.1,.6),1)
            m = m | m.T
            adj = [np.flatnonzero(v).tolist() for v in m]
            labels = rng.integers(0,3,n)
            labels[0] = 1
            p = set(np.flatnonzero(labels==1))
            u = set(np.flatnonzero(labels==2))
            targets = set(np.flatnonzero(rng.random(n)<.3))
            outcomes = set()
            for b in product((0,1),repeat=len(u)):
                allowed = labels==1
                allowed[sorted(u)] = b
                outcomes.add(frozenset(p & set(np.flatnonzero(hits(closure(m,allowed),targets)))))
            for a,b in product(outcomes,repeat=2):
                self.assertIn(a|b,outcomes)
            fixed = set.intersection(*map(set,outcomes))
            possible = set.union(*map(set,outcomes))
            yes = (set(np.flatnonzero(rng.random(n)<.5)) & possible) | fixed
            cost = min(len(o^yes) for o in outcomes)
            self.assertEqual(distance(adj,targets,p,u,yes,p-yes),cost)
            kind,s,neg,bound = classify(adj,targets,p,u,yes,p-yes)
            self.assertEqual(kind=='compatible',cost==0)
            if cost:
                core = set(neg)|{s}
                self.assertFalse(any(not ((o^yes)&core) for o in outcomes))
                for v in core:
                    self.assertTrue(any(not ((o^yes)&(core-{v})) for o in outcomes))
            def pairs_valid(y):
                return all(any(not ((o^y)&set(pair)) for o in outcomes)
                           for pair in combinations(p,2))
            candidates = (fixed | set(c) for j in range(len(possible-fixed)+1)
                          for c in combinations(possible-fixed,j))
            pair_cost = min(len(y^yes) for y in candidates if pairs_valid(y))
            self.assertEqual(bound,pair_cost)

    def test_arbitrary_order(self):
        for k in range(2,10):
            # start 0, root 1, k optional bridges, each with one observed leaf
            adj = [[] for _ in range(2+2*k)]
            for i in range(2,k+2):
                for j in (0,1,i+k):
                    adj[j].append(i)
                    adj[i].append(j)
            leaves = set(range(k+2,2+2*k))
            args = adj,{1},leaves|{0,1},set(range(2,k+2)),{0},leaves
            kind,s,neg,bound = classify(*args)
            self.assertEqual((kind,s,set(neg),bound),('higher',0,leaves,0))
            self.assertEqual(distance(*args),1)
