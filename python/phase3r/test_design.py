"""Independent world enumeration and ledger checks."""
import csv
from itertools import product, combinations
import unittest
import numpy as np
from phase3m.network import flood
from phase3q.policies import bits, flood_factory, singles
from .design import choose, certificate, plan
from .study import ROOT


class Design(unittest.TestCase):
    def test_one_error(self):
        adj = [[1,2],[0,3],[0,3],[1,2,4],[3]]
        f = flood_factory(adj,{4})
        for state in product(range(3),repeat=4):
            # 0 or 1 reported, 2 not inspected
            seen = [i for i,v in enumerate(state,1) if v!=2]
            u = 30 ^ bits(seen)
            p = 1 | bits(i for i in seen if state[i-1])
            feasible = []
            for world in product((0,1),repeat=4):
                if sum(world[i-1]!=state[i-1] for i in seen)<=1:
                    feasible.append(flood(adj,{4},[True,*world]))
            expected = bits(set.intersection(*feasible)),bits(set.union(*feasible))
            self.assertEqual(certificate(f,p,u,bits(seen),True),expected)

    def test_pair_score(self):
        rng = np.random.default_rng(941)
        for _ in range(100):
            m = np.triu(rng.random((8,8))<.33,1)
            m = m | m.T
            adj = [np.flatnonzero(r).tolist() for r in m]
            f = flood_factory(adj,{7})
            degree = list(map(len,adj))
            u = 60
            states = [(131,3),(65,1)]
            def score(group):
                total = 0
                for values in product([0,1],repeat=len(group)):
                    opened = sum(x*v for x,v in zip(group,values))
                    for p,e in states:
                        lo = f(p|opened)
                        hi = f(p|opened|(u^sum(group)))
                        total += (e & ~(hi^lo)).bit_count()
                return total
            candidates = sorted(singles(u),key=lambda x:(-score([x]),-degree[x.bit_length()-1],x))
            ideal = max(combinations(candidates,2),key=score)
            self.assertEqual(choose(f,states,u,degree,dict.fromkeys(candidates,1),2,'pair',0),ideal[0])

    def test_cap(self):
        adj = [[1],[0,2],[1,3],[2]]
        for rule in ('gain','ratio','weighted'):
            outcome,visits = plan(flood_factory(adj,{3}),[(9,1)],6,[1,2,2,1],
                                  lambda x:[True],rule,{2:245,4:60},240,1)
            self.assertEqual(visits,[4])
            self.assertEqual(outcome,[0,0,60,1])

    def test_replay(self):
        with (ROOT/'cluster.csv').open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(sum(10*int(r['greedy'])<int(r['random_sum10']) for r in rows),73)
        self.assertEqual(sum(int(r['greedy']) for r in rows),14787)
        self.assertEqual(sum(int(r['ambiguous']) for r in rows),16988)
        for name in ('costs','nairobi'):
            with (ROOT/(name+'.csv')).open() as f:
                for r in csv.DictReader(f):
                    self.assertLessEqual(float(r['minutes']),240*(10 if name=='costs' else 100))
                    self.assertTrue(0<=int(r['resolved_isolated'])<=int(r['isolated']))
                    self.assertTrue(int(r['resolved_isolated'])<=int(r['resolved'])<=int(r['ambiguous']))
