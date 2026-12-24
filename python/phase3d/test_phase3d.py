import itertools
import unittest
import numpy as np
from .bounds import audit_rate,invert,limits,enclosed,decide,cp
from .frontier import classify,barrier,critical
from .study import SHAPE,design


class Tests(unittest.TestCase):
    def test_shapes(self):
        np.testing.assert_array_equal(enclosed(SHAPE),[0,1,0,0,1])

    def test_hidden(self):
        p,r=design(np.arange(5),np.full(5,3))
        np.testing.assert_allclose(audit_rate(p,r),.125)
        intensity=280/(1-p)
        gate=(1-p)*8/7
        np.testing.assert_allclose(intensity*gate/8,40)
        np.testing.assert_allclose(intensity*(1-gate+gate/8),intensity*p)

    def test_inverse(self):
        q=np.linspace(0,1,100)
        for r in (1/7,.5,1.,2.):
            np.testing.assert_allclose(audit_rate(invert(q,r),r),q)

    def test_rectangle_exhaustive(self):
        states=np.array(list(itertools.product([False,True],repeat=9)))
        # On 3x3 a low centre is enclosed iff all four axial neighbours are high.
        truth=(~states[:,4])&states[:,[1,3,5,7]].all(1)
        np.testing.assert_array_equal(enclosed(states.reshape(-1,3,3)),truth)
        g=np.random.default_rng(54)
        for _ in range(200):
            lo=g.random(9)<.3
            hi=lo|(g.random(9)<.4)
            subset=truth[((states>=lo)&(states<=hi)).all(1)]
            self.assertEqual(decide(lo.reshape(1,3,3),hi.reshape(1,3,3))[0],
                             int(subset[0]) if subset.min()==subset.max() else -1)

    def test_independent_algorithms(self):
        g=np.random.default_rng(701)
        for n in [50,200,1000]:
            x=g.integers(0,n+1,(150,7,7))
            lo,hi=cp(n)
            d=decide(*limits(x,n))
            for z,expected in zip(x,d):
                got,path=classify(lo[z],hi[z],.5,1.)
                self.assertEqual(got,expected)
                self.assertEqual(path[0],(3,3))
                self.assertTrue(0 in path[-1] or 6 in path[-1])
                self.assertTrue((np.abs(np.diff(path,axis=0)).sum(1)==1).all())

    def test_shared_ratio(self):
        q=np.full((7,7),.125)
        self.assertEqual(classify(q,q,1/7,1.)[0],-1)
        self.assertEqual(classify(q,q,1/7,1.,True)[0],0)
        self.assertAlmostEqual(barrier(critical(q))[0],1/3)

    def test_common_ratio_enumeration(self):
        g=np.random.default_rng(18)
        for _ in range(100):
            q=g.uniform(.05,.6,(5,5))
            t=critical(q)
            ratios=np.unique(np.r_[.2,1.,t[(t>.2)&(t<1)]])
            truth=enclosed(t[None,:,:]>ratios[:,None,None])
            self.assertEqual(classify(q,q,.2,1.,True)[0],
                             int(truth[0]) if truth.min()==truth.max() else -1)

    def test_endpoints(self):
        l,h=cp(200)
        self.assertEqual((l[0],h[-1]),(0,1))
        self.assertEqual(barrier(np.full((3,3),np.inf))[0],np.inf)
        z=np.full((1,3,3),.3)
        self.assertEqual(decide(z,z)[0],0)

    def test_anchor_design(self):
        from .anchor import design as plan
        from scipy.stats import binom
        for count in (1,16,49):
            n,k,f,p=plan(locations=count)
            self.assertLessEqual(f*count,.05)
            self.assertGreaterEqual(p,.95)
            for m in range(1,n):
                v=np.arange(m+1)
                self.assertFalse(((binom.sf(v,m,.125)<=.05/count)&(binom.sf(v,m,.5)>=.95)).any())
