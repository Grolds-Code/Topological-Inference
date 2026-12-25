import io
import unittest
from contextlib import redirect_stdout
import numpy as np
from .study import ROOT, CASES, adaptive, simulate, report, upper
from .bounds import necessary, sufficient
from .challenge import challenge
from phase3d.bounds import enclosed


class Recovery(unittest.TestCase):
    def test_replay(self):
        out = io.StringIO()
        with np.load(ROOT/'records.npz') as data, redirect_stdout(out):
            for case in CASES:
                a = data[case]
                self.assertEqual(a.shape,(10000 if case in CASES[:2] else 2000,17))
                np.testing.assert_array_equal(a[:20],simulate(case,20))
                self.assertTrue(np.isin(a[:,2::4],[-1,0,1]).all())
                self.assertTrue(((a[:,2::4]==-1)|(a[:,2::4]==a[:,1::4])).all())
                self.assertTrue((a[:,3::4]<=810).all())
                report(case,a)
            np.testing.assert_array_equal(data['challenge'],challenge())
        self.assertEqual(out.getvalue(),(ROOT/'results.txt').read_text())

    def test_noiseless_search(self):
        for bits in range(512):
            h = ((bits>>np.arange(9))&1).astype(bool)
            prefix = h[:,None]*np.arange(1,51)
            guess,used = adaptive(prefix,3)
            self.assertLessEqual(used,810)
            self.assertEqual(enclosed(guess.reshape(1,3,3))[0],enclosed(h.reshape(1,3,3))[0])

    def test_budget_exhaustion(self):
        prefix = np.tile(np.floor(.29*np.arange(1,51)).astype(int),(169,1))
        self.assertEqual(adaptive(prefix,13)[1],810)

    def test_twelve_pivotal_high_sites(self):
        i,j = np.indices((9,9))
        h = np.maximum(abs(i-4),abs(j-4))==2
        flips = np.repeat(h[None],16,axis=0)
        flips[np.arange(16),*np.where(h)] = False
        self.assertTrue(enclosed(h[None])[0])
        self.assertEqual((~enclosed(flips)).sum(),12)

    def test_information_bounds(self):
        self.assertGreater(12*necessary(.28,.32),1960)
        self.assertLess(12*necessary(.125,.5),70)
        self.assertLessEqual(sufficient(.125,.5)[2],.05)
        self.assertAlmostEqual(upper(0,10000),1-.05**.0001)
