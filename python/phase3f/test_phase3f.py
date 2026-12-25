import unittest
import numpy as np
from scipy.stats import binom
from .verify import propose,verify,cutoffs,monitor
from .checks import read,reuse
from .study import batch
from phase3d.bounds import decide,enclosed


class Check(unittest.TestCase):
    def test_all_small_and_random_grids(self):
        small=((np.arange(512)[:,None]>>np.arange(9))&1).reshape(-1,3,3).astype(bool)
        random=np.random.default_rng(28).random((1000,7,7))<.43
        for grids in (small,random):
            lo=np.zeros(grids.shape)
            hi=np.ones(grids.shape)
            for a,l,u in zip(grids,lo,hi):
                c=propose(a)
                self.assertEqual(len(c.sites),len(set(c.sites)))
                np.testing.assert_array_equal(a.ravel()[list(c.sites)],c.high)
                l.flat[list(c.sites)]=c.high
                u.flat[list(c.sites)]=c.high
                self.assertEqual(verify(c,100*np.array(c.high,int),100),int(c.enclosed))
            np.testing.assert_array_equal(decide(lo,hi),enclosed(grids))

    def test_directional_size(self):
        for n in {1960//k for k in range(1,50)}:
            for eps in [0,.05]:
                l,h=cutoffs(n,.05,eps)
                self.assertLessEqual(binom.cdf(l,n,(1-eps)*.30),.05)
                self.assertLessEqual(binom.sf(h-1,n,(1-eps)*.30+eps),.05)
                self.assertLess(l,h)

    def test_no_flipping(self):
        c=propose(np.ones((7,7),bool))
        self.assertEqual(verify(c,[0],200),-1)
        with self.assertRaises(ValueError):
            verify(c,[201],200)

    def test_warning(self):
        a=np.zeros((3,7,7),int)
        b=a.copy()
        b[1,0,0]=200
        np.testing.assert_array_equal(monitor(a,b,200),[False,True,False])

    def test_reuse(self):
        _,valid,invalid=reuse()
        self.assertLessEqual(valid,.05)
        self.assertGreater(invalid,.05)

    def test_shared_law(self):
        self.assertAlmostEqual((1/7)*.5/(.5+(1/7)*.5),.125)
        self.assertEqual(read('shared')[:,3].sum(),0)

    def test_replay(self):
        for name in ['primary','equal','near','hidden','shared','contaminated']:
            np.testing.assert_array_equal(read(name)[:500],batch(name,0))

    def test_replication_archive(self):
        from .study import ROOT
        a=np.fromfile(ROOT/'replicate.bin',dtype='i1').reshape(-1,4).astype(int)
        self.assertEqual(a.shape,(20000,4))
        y,s,f,k=a.T
        self.assertTrue(np.all((k>=1)&(k<=49)))
        self.assertTrue(np.isin(y,[0,1]).all())
        self.assertTrue(np.isin(s,[-1,0,1]).all())
        np.testing.assert_array_equal(s,f)
        self.assertEqual(np.sum(s==y),13456)
        self.assertFalse(((s>=0)&(s!=y)).any())
        self.assertAlmostEqual(np.mean(k*np.minimum(1960//k,160)),785.695)
