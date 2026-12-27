import csv
from itertools import product
import unittest
import numpy as np
from phase3o.test_repair import graphs, subsets, closure, hits
from .solve import nearest
from .study import ROOT


class Exact(unittest.TestCase):
    def test_brute_force(self):
        # 0 closed, 1 hidden, 2 positive unqueried, 3 predicted no, 4 predicted yes
        for g in graphs(3):
            for state in product(range(5), repeat=3):
                s = np.array(state)
                e = s >= 3
                if not e.any():
                    continue
                worlds = []
                for bits in subsets(int((s==1).sum())):
                    live = s>=2
                    live[s==1] = bits
                    worlds.append(closure(g, live))
                for mask in subsets(3):
                    targets = set(np.flatnonzero(mask))
                    outcomes = np.array([e & hits(m, targets) for m in worlds])
                    guess = s==4
                    loss = (outcomes ^ guess).sum(1)
                    expected = sorted(set(map(tuple, outcomes[loss==loss.min()])),
                                      key=lambda v:(sum(v),v))
                    q, ambiguous, solutions = nearest(g, targets, s>=2, s==1, e, guess)
                    self.assertEqual(list(map(tuple, solutions)), expected)
                    np.testing.assert_array_equal(ambiguous, outcomes.any(0) ^ outcomes.all(0))
                    np.testing.assert_array_equal(q, np.where(ambiguous,guess,outcomes[0]))

    def test_shared_switch(self):
        for k in (2,3,8):
            g = np.zeros((k+2,k+2),bool)
            g[:-1,-1] = g[-1,:-1] = True
            i = np.arange(k+2)
            q, amb, opts = nearest(g,{k},i<=k,i>k,i<k,i<k//2)
            self.assertEqual(amb.sum(), k)
            self.assertEqual((q ^ opts[0]).sum(), k//2)
            self.assertEqual(len(opts), 1+(k%2==0))
            self.assertFalse(opts[0].any())

    def test_ledger(self):
        with (ROOT/'affected.csv').open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows),208)
        self.assertEqual(len({tuple(list(r.values())[:4]) for r in rows}),208)
        for row in rows:
            r = {k:int(v) for k,v in list(row.items())[4:]}
            self.assertEqual(r['fixed']+r['introduced'],r['edits'])
            self.assertEqual(r['projected_errors']-r['fixed']+r['introduced'],r['final_errors'])
            self.assertTrue(r['best_errors']<=r['final_errors']<=r['worst_errors'])
            self.assertTrue(0<r['edits']<=r['ambiguous']//2)

    def test_random_graphs(self):
        rng = np.random.default_rng(1215)
        for _ in range(600):
            n = int(rng.integers(4,11))
            g = np.triu(rng.random((n,n)) < rng.uniform(.1,.6),1)
            g |= g.T.copy()
            s = rng.integers(0,5,n)
            e = s>=3
            guess = s==4
            targets = set(np.flatnonzero(rng.random(n)<.25))
            possible = set()
            for bits in subsets(int((s==1).sum())):
                live = s>=2
                live[s==1] = bits
                possible.add(tuple(e & hits(closure(g,live),targets)))
            def distance(v):
                return (guess != v).sum()
            best = min(map(distance,possible))
            expected = sorted([v for v in possible if distance(v)==best],
                              key=lambda v:(sum(v),v))
            opts = nearest(g,targets,s>=2,s==1,e,guess)[2]
            self.assertEqual(list(map(tuple,opts)),expected)
