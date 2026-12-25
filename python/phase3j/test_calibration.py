import unittest
from contextlib import redirect_stdout
from io import StringIO
import numpy as np
from scipy.special import expit,logit
from .study import ROOT,CASES,enclosed,simulate,report
from .calibration import bounds,calibrate
from .identification import minimum_sites,shift_window
from . import follow


class Identification(unittest.TestCase):
    def test_oracle_exhaustive(self):
        code = np.arange(512)
        grids = ((code[:,None]>>np.arange(9))&1).reshape(-1,3,3).astype(bool)
        labels = enclosed(grids)
        sizes = grids.sum((1,2))
        for bits,h,y in zip(code,grids,labels):
            changes = code[labels!=y]^bits
            decisive = ((changes[:,None]&code)!=0).all(0)
            self.assertEqual(minimum_sites(h),sizes[decisive].min())

    def test_window(self):
        g = np.random.default_rng(443)
        for _ in range(100):
            q = g.uniform(.02,.35,(7,7))
            lo,hi = shift_window(q)
            b = np.linspace(-1,3,51)
            y = enclosed(expit(logit(q)+b[:,None,None])>.30)
            np.testing.assert_array_equal(y,(b>lo)&(b<=hi))

    def test_same_routine_and_centre(self):
        i,j = np.indices((9,9))
        ring = np.maximum(abs(i-4),abs(j-4))==2
        opened = ring.copy()
        opened[2,4] = False
        p = np.where(np.stack([ring,opened]),.5,.125)
        q = expit(logit(p)-np.where(p>.3,np.log(7.),0.))
        np.testing.assert_allclose(q,.125)
        self.assertEqual(p[0,4,4],p[1,4,4])
        np.testing.assert_array_equal(enclosed(p>.30),[True,False])

    def test_coverage_logic(self):
        g = np.random.default_rng(747)
        p = g.uniform(.03,.85,(200,9,9))
        b = g.uniform(0,.4,p.shape)
        q = expit(logit(p)-b).reshape(200,-1)
        a = np.tile([0,4,40,55,80],(200,1))
        z = p.reshape(200,-1)[:,a[0]]
        out,bad = calibrate((q-.001,q+.001),a,(z-.001,z+.001),.4)
        self.assertFalse(bad.any())
        self.assertTrue(((out==-1)|(out==enclosed(p>.30))).all())
        with self.assertRaises(ValueError):
            calibrate((q-.001,q+.001),a,(z-.001,z+.001),-.1)

    def test_limits(self):
        x = np.zeros((2,9),int)
        x[1] = 500
        sites = np.array([[0,1],[0,1]])
        d,bad = calibrate(bounds(x,500),sites,bounds(x[:,:2],500),0)
        self.assertFalse(bad.any())
        self.assertEqual(d[1],-1)  # all-success samples leave the common shift unbounded below
        direct = np.array([[0,4],[0,4]])
        d,bad = calibrate(bounds(x,500),direct,bounds(x[:,:2],500),0)
        self.assertEqual(d[1],0)
        ext = np.array([[5,495],[495,5]])
        d,bad = calibrate(bounds(x*0+150,500),sites,bounds(ext,500),0)
        self.assertTrue(bad.all())
        self.assertTrue((d==-1).all())

    def test_archives(self):
        out = StringIO()
        with np.load(ROOT/'records.npz') as data, redirect_stdout(out):
            for case in CASES:
                a = data[case]
                self.assertEqual(a.shape[0],3000 if case in CASES[:2] else 1000)
                self.assertTrue(np.isin(a[:,:,1::3],[-1,0,1]).all())
                report(case,a)
        self.assertEqual(out.getvalue(),(ROOT/'results.txt').read_text())
        out = StringIO()
        with np.load(ROOT/'follow.npz') as data, redirect_stdout(out):
            for k,a in zip(('primary','A','B'),follow.run()):
                np.testing.assert_array_equal(data[k],a)
            np.testing.assert_array_equal(data['A'][:,1],data['B'][:,1])
            follow.report(data['primary'],data['A'],data['B'])
        self.assertEqual(out.getvalue(),(ROOT/'follow.txt').read_text())

    def test_reduced(self):
        from .path_check import reduced,propose,run,report as path_report
        from .calibration import classify
        grids = ((np.arange(512)[:,None]>>np.arange(9))&1).astype(bool)
        lo = np.zeros_like(grids,float)
        hi = np.ones_like(lo)
        for i,h in enumerate(grids):
            claim = reduced(propose(h.reshape(3,3)))
            lo[i,list(claim.sites)] = hi[i,list(claim.sites)] = claim.high
        np.testing.assert_array_equal(classify(lo,hi),enclosed(grids.reshape(-1,3,3)))
        with np.load(ROOT/'path.npz') as data:
            a = data['records']
        np.testing.assert_array_equal(run(50),a[:50])
        for j in [1,5]:
            d,c,r,k = a[:,j:j+4].T
            self.assertTrue((k<=c).all())
            self.assertTrue(((d<0)|(d==r)).all())
        out = StringIO()
        with redirect_stdout(out):
            path_report(a)
        self.assertEqual(out.getvalue(),(ROOT/'path.txt').read_text())
