import unittest
from random import Random
from phase4c.hierarchy import orders
from phase4d.examples import star
from phase4b.boundary import encode
from phase3q.policies import bits
from .study import run, sufficient, rank, omit


class PolicyTests(unittest.TestCase):
    def test_projection_checks(self):
        for m in (2,3,4):
            for spare in (True,False):
                z = star(m, spare)
                g,t,p,q = encode(z.adj),bits(z.t),bits(z.p),bits(z.q)
                for a in z.d:
                    for outcome in (set(), {a}):
                        expected = orders(z.adj,z.p | outcome,z.d-{a},z.t,z.q)[1]<=2
                        self.assertEqual(sufficient(g,t,p|bits(outcome),bits(z.d-{a}),q),expected)

    def test_visits(self):
        z = star(4)
        g,t,p,q = encode(z.adj),bits(z.t),bits(z.p),bits(z.q)
        costs = {1<<i: 90 for i in z.d}
        def replay(y, **options):
            return run(g,t,p,t,q,y,costs,'pair',**options)
        self.assertEqual(replay(p)[:4],[3,270,1,1])
        self.assertEqual(replay(p,travel=True)[:4],[2,180,0,0])
        self.assertEqual(replay(p | 2)[:4],[1,90,1,1])
        self.assertEqual(replay(p,stress='flip')[:4],[1,90,1,0])
        self.assertGreater(replay(p,stress='flip')[6],0)
        self.assertEqual(replay(p,stress='edge',rng=Random(3))[-2].split('-')[0],'1')
        costs[4] = 60
        self.assertEqual(rank(g,t,p,t,q,costs,'pair_cost')[0],4)
        self.assertEqual(rank(g,t,p,t,q,costs,'pair')[0],2)
        self.assertFalse(omit(g,1,2)[0] & 2)
        self.assertFalse(omit(g,1,2)[1] & 1)

    def test_unaffordable(self):
        z = star(3)
        g,t,p,q = encode(z.adj),bits(z.t),bits(z.p),bits(z.q)
        r = run(g,t,p,t,q,p,{2:241,4:240,8:246},'pair',travel=True)
        self.assertEqual(r[-2],'2')
        self.assertEqual(r[1],240)


    def test_certificates(self):
        from phase4d.design import Design
        from phase4d.examples import switch
        from phase4c.hierarchy import network
        from .durability import certify
        from itertools import combinations
        rng = Random(45131)
        cases = [star(3), star(3,True), switch(2), switch(3)]
        for _ in range(400):
            adj = network(9, (e for e in combinations(range(9),2) if rng.random()<.24))
            p = set(range(4))
            t = {i for i in range(9) if rng.random()<.25}
            cases.append(Design(adj,p,set(range(4,9)),t,p))
        for z in cases:
            args = encode(z.adj), bits(z.t), bits(z.p), bits(z.d), bits(z.q)
            exact = z.safe('durable',frozenset(),z.d)
            self.assertEqual(certify(*args,limit=7),'certified' if exact else 'fails')
            self.assertIn(certify(*args,limit=1),('unresolved','certified') if exact else ('unresolved','fails'))


if __name__=='__main__':
    unittest.main()
