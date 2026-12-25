import io
import unittest
from contextlib import redirect_stdout
import numpy as np
from phase3g.study import adaptive
from phase3g.bounds import kl
from .study import ROOT,CASES,simulate,report,enclosed
from .methods import interval,marked,scout,T,matrices
from .information import bound
from . import follow


class Phase3H(unittest.TestCase):
    def test_all_filtrations(self):
        g = np.random.default_rng(348)
        fields = g.integers(0,11,(250,7,7))/10
        bars = np.array([interval(f)[:2] for f in fields])
        for t in np.arange(11)/10:
            np.testing.assert_array_equal(enclosed(fields>t),(bars[:,0]<=t)&(bars[:,1]>t))
        for f in fields:
            c = marked(f)
            for value in (True,False):
                h = np.full(f.shape,value)
                h.flat[list(c.sites)] = c.high
                self.assertEqual(enclosed(h[None])[0],c.enclosed)
                np.testing.assert_array_equal(f.ravel()[list(c.sites)]>T,c.high)

    def test_equivalence(self):
        g = np.random.default_rng(38)
        for _ in range(100):
            x = g.binomial(1,.31,(81,50)).cumsum(1)
            f,s = scout(x,810,True)
            b,k = adaptive(x,9)
            np.testing.assert_array_equal(f.ravel()>T,b)
            self.assertEqual(s,k)

    def test_cut(self):
        i,j = np.indices((9,9))
        r = np.maximum(abs(i-4),abs(j-4))
        for mask,size in [(r==2,12),((r==1)|(r==3),4)]:
            centre,edge = bound(np.where(mask,.50,.125))
            self.assertAlmostEqual(edge,size*kl(.90,.05)/kl(.50,T))
            self.assertAlmostEqual(centre,kl(.90,.05)/kl(.125,T))
        with self.assertRaises(ValueError):
            bound(np.full((5,5),.10))

    def test_cv(self):
        _,weights = matrices(9)
        np.testing.assert_allclose(weights.sum(axis=2),1)
        self.assertFalse(np.diagonal(weights,axis1=1,axis2=2).any())

    def test_records(self):
        out = io.StringIO()
        with np.load(ROOT/'records.npz') as data, redirect_stdout(out):
            for case in CASES:
                a = data[case]
                np.testing.assert_array_equal(a[:25],simulate(case,25))
                self.assertTrue(((a[:,1::5]==-1)|(a[:,1::5]==a[:,5::5])).all())
                report(case,a)
        self.assertEqual(out.getvalue(),(ROOT/'results.txt').read_text())
        a = np.fromfile(ROOT/'follow.bin','i1').reshape(4000,7)
        np.testing.assert_array_equal(a[:40],follow.run(40))
        out = io.StringIO()
        with redirect_stdout(out):
            follow.report(a)
        self.assertEqual(out.getvalue(),(ROOT/'follow.txt').read_text())
