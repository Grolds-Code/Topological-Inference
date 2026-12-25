import unittest
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
import numpy as np
from phase3f.verify import Claim
from .checks import crossing
from .online import confirm
from .study import ROOT,CASES,report,simulate
from .policy import thresholds,allocate,spatial,sequential,CAP,T


class Study(unittest.TestCase):
    def test_boundary(self):
        for high in [True,False]:
            self.assertLessEqual(crossing(high),.05)
            # Check the rejection boundary and its neighbour at every time.
            n = np.arange(1,CAP+1)
            q,r = (.45,.60) if high else (.10,.20)
            cut = thresholds(high)
            for x,passed in [(cut,True),(cut+(-1 if high else 1),False)]:
                ok = (x>=0)&(x<=n)
                def likelihood(v):
                    return x*np.log(v/T)+(n-x)*np.log((1-v)/(1-T))
                test = np.logaddexp(likelihood(q),likelihood(r))>=np.log(40)
                self.assertTrue((test[ok]==passed).all())

    def test_recursion(self):
        for high in [True,False]:
            mass = 0.
            claim = Claim(False,(0,),(high,))
            for bits in product((0,1),repeat=11):
                trial = iter(bits)
                d,_ = confirm(claim,lambda _:next(trial),11,representative=True)
                if d==0:
                    mass += T**sum(bits)*(1-T)**(11-sum(bits))
            self.assertAlmostEqual(mass,crossing(high,11))

    def test_stream_equivalence(self):
        g = np.random.default_rng(215)
        c = Claim(True,(0,1,2,3,4),(False,True,True,True,True))
        for block in (1,10):
            for _ in range(70):
                budget = int(g.integers(1,CAP+1))
                events = g.random((5,budget))<np.array([.11,.51,.66,.57,.61])[:,None]
                feeds = list(map(iter,events))
                d,cost = confirm(c,lambda i:next(feeds[i]),budget,representative=True,block=block)
                self.assertEqual((d,cost),sequential(c,events,range(5),budget,block))
                self.assertLessEqual(cost,budget)
        self.assertEqual(confirm(c,None,500,representative=False),(-1,0))

    def test_estimators(self):
        m = np.full(81,10)
        np.testing.assert_allclose(spatial(m*T,m,9),T)
        sizes = allocate(np.array([0,.3,.31,1]),1300)
        self.assertTrue((sizes>0).all() and sizes.sum()<=1300)

    def test_archive(self):
        out = StringIO()
        with np.load(ROOT/'records.npz') as data, redirect_stdout(out):
            for case in CASES:
                a = data[case]
                self.assertEqual(a.shape,(3000 if case in CASES[:2] else 750,14))
                np.testing.assert_array_equal(a[:16],simulate(case,16))
                for j in (1,3,5):
                    self.assertTrue(((a[:,j]==-1)|(a[:,j]==a[:,13])).all())
                report(case,a)
        self.assertEqual(out.getvalue(),(ROOT/'results.txt').read_text())
