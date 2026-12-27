"""Independent checks using enumeration of full worlds and set-valued floods."""
import unittest
from itertools import combinations, product
import numpy as np
from phase3m.network import flood
from .policies import bits, flood_factory, trace, ranking, ambiguity, geographic
from .exact import benchmark


class Observation(unittest.TestCase):
    def test_exact(self):
        rng = np.random.default_rng(700)
        for _ in range(80):
            n = 7
            matrix = np.triu(rng.random((n,n))<.32,1)
            matrix = matrix | matrix.T
            adj = [list(np.flatnonzero(row)) for row in matrix]
            degree = list(map(len,adj))
            targets = {6,3}
            f = flood_factory(adj, targets)
            live = {0,1,6}
            starts = {0,1}
            hidden = (2,3,4,5)
            worlds = list(product((0,1),repeat=4))
            answers = {}
            for w in worlds:
                active = live | {i for i,v in zip(hidden,w) if v}
                reached = flood(adj,targets,[i in active for i in range(n)])
                self.assertEqual(f(bits(active)),bits(reached))
                answers[w] = reached & starts

            def unresolved(ws):
                vs = [answers[w] for w in ws]
                return len(set.union(*vs)-set.intersection(*vs))

            initial = unresolved(worlds)
            def value(ws, left, depth, adaptive):
                if not depth:
                    return initial-unresolved(ws)
                choices = []
                for i in left:
                    branches = [[w for w in ws if w[i]==b] for b in (0,1)]
                    score = sum(value(part,left-{i},depth-1,adaptive) for part in branches)/2
                    immediate = initial-sum(unresolved(part) for part in branches)/2
                    choices.append((immediate,degree[hidden[i]],-i,score))
                return max(v[-1] for v in choices) if adaptive else max(choices)[-1]
            for budget in (1,2,3):
                a = benchmark(f,(bits(live),bits(starts)),bits(hidden),degree,lambda x:False,budget)
                scores = []
                for subset in combinations(range(4),budget):
                    buckets = {}
                    for w in worlds:
                        buckets.setdefault(tuple(w[j] for j in subset),[]).append(w)
                    scores.append(initial-sum(map(unresolved,buckets.values()))/len(buckets))
                self.assertEqual(a[0],initial)
                self.assertAlmostEqual(a[1],sum(scores)/len(scores))
                self.assertEqual(a[2],value(worlds,set(range(4)),budget,False))
                self.assertEqual(a[3],max(scores))
                self.assertEqual(a[4],value(worlds,set(range(4)),budget,True))

    def test_complements(self):
        # 0--1--2--5 and 0--3--4--5.
        f = flood_factory([[1,3],[0,2],[1,5],[0,4],[3,5],[2,4]],{5})
        p = bits([0,5])
        h = bits([1,2,3,4])
        for i in range(1,5):
            for v in (0,1):
                self.assertEqual(ambiguity(f,p | (v<<i),h ^ (1<<i),1),1)
        self.assertEqual(ambiguity(f,p|6,h^6,1),0)
        self.assertEqual(ambiguity(f,p,h^10,1),0)

    def test_shared_observation(self):
        f = flood_factory([[1],[0,2],[1,3],[2]],{3})
        states = [(9,1),(9,1)]
        seen = []
        def observe(x):
            self.assertNotIn(x,seen)
            seen.append(x)
            return [True,False]
        self.assertEqual(trace(f,states,6,[1,2,2,1],observe),[1,2,2,2,2])
        self.assertEqual(len(seen),2)
        self.assertEqual(ranking(f,states,6,[1,2,2,1]),[2,4])

    def test_geography(self):
        x = np.array([0.,1.,4.,9.])
        self.assertEqual(geographic(abs(x[:,None]-x),x==0),[8,4,2])

    def test_ledgers(self):
        import csv
        from .study import ROOT, METHODS
        with (ROOT/'counties.csv').open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows),47*2*5)
        with (ROOT.parent/'phase3o/audit.csv').open() as f:
            base = {(r['county'],r['mask']):r for r in csv.DictReader(f) if r['method']=='rebuilt'}
        for key,ref in base.items():
            group = [r for r in rows if (r['county'],r['mask'])==key]
            self.assertEqual([r['method'] for r in group],METHODS)
            self.assertEqual(group[-1]['b1'],group[-2]['b1'])
            for r in group:
                a = int(r['ambiguous'])
                self.assertEqual(r['queries'],ref['queries'])
                self.assertEqual(a,int(ref['queries'])-int(ref['certain'])-int(ref['impossible']))
                gains = [float(r['b'+str(i)]) for i in range(1,6)]
                self.assertEqual(sorted(gains),gains)
                self.assertTrue(0<=gains[0]<=gains[-1]<=a)
                if int(r['hidden'])<=5:
                    self.assertEqual(gains[-1],a)
        with (ROOT/'benchmark.csv').open() as f:
            for r in csv.DictReader(f):
                self.assertTrue(float(r['model_random'])<=float(r['model_fixed'])+1e-8)
                self.assertTrue(float(r['model_fixed'])<=float(r['model_tree'])<=int(r['ambiguous']))
                self.assertTrue(float(r['model_greedy'])<=float(r['model_tree']))
