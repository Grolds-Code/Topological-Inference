import unittest
from contextlib import redirect_stdout
from io import StringIO
import numpy as np
from phase3i.policy import thresholds
from phase3j.follow import split as old_split
from phase3j.identification import minimum_sites
from .study import ROOT,CASES,simulate,report,split,enclosed,plan,verify
from .verify import boundary
from .follow import run,report as follow_report


class Placement(unittest.TestCase):
    def test_exhaustive_subsets(self):
        ids = np.arange(512)
        grids = ((ids[:,None]>>np.arange(9))&1).astype(bool).reshape(-1,3,3)
        truth = enclosed(grids)
        # For each possible truth assignment, mark every mask that forces it,
        # then minimise over submasks using a subset dynamic program.
        for i,h in enumerate(grids):
            changes = ids[truth!=truth[i]]^i
            force = ((changes[:,None]&ids)!=0).all(axis=0)
            minimum = np.where(force,grids.sum(axis=(1,2)),10)
            for bit in 1<<np.arange(9):
                minimum = np.minimum(minimum,minimum[ids&~bit])
            # All 512 possible maps, 8 deterministically spaced masks plus full access.
            for j in list((i+np.arange(8)*63)%512)+[511]:
                c = plan(h,grids[j])
                self.assertEqual(10 if c is None else len(c.sites),minimum[j])
                if c is not None:
                    mask = sum(1<<int(v) for v in c.sites)
                    self.assertTrue(force[mask])
                    self.assertEqual(mask&j,mask)
                    self.assertEqual(c.enclosed,truth[i])
                    np.testing.assert_array_equal(h.ravel()[list(c.sites)],c.high)

    def test_random_grid(self):
        rng = np.random.default_rng(542)
        for n in (9,13,31):
            for _ in range(25):
                h = rng.random((n,n))<.52
                h[n//2,n//2] = False
                c = plan(h)
                self.assertEqual(len(c.sites),minimum_sites(h))
                for b in (True,False):
                    z = np.full_like(h,b)
                    z.flat[list(c.sites)] = c.high
                    self.assertEqual(enclosed(z[None])[0],c.enclosed)
        counts = rng.integers(0,2001,(150,81))
        np.testing.assert_array_equal(split(counts),old_split(counts))

    def test_evidence(self):
        for high in (True,False):
            np.testing.assert_array_equal(boundary(high,20),thresholds(high)[:750])
            for threshold in (6,60):
                n = np.arange(1,751)
                cut = boundary(high,threshold)
                for x,expect in [(cut,True),(cut+(-1 if high else 1),False)]:
                    valid = (x>=0)&(x<=n)
                    a,b = [x*np.log(q/.3)+(n-x)*np.log((1-q)/.7)
                           for q in ((.45,.6) if high else (.10,.20))]
                    self.assertTrue(((np.logaddexp(a,b)>=np.log(2*threshold))[valid]==expect).all())

    def test_no_reuse(self):
        # A ring with a hidden opening triggers another visit to the gate.
        from .verify import hit
        g = np.zeros((9,9),bool)
        i,j = np.indices(g.shape)
        g[np.maximum(abs(i-4),abs(j-4))==2] = True
        c = plan(g)
        gate = int(c.sites[1])
        seen = {}
        class Track:
            def __init__(self,site):
                self.site = site
            def __getitem__(self,s):
                seen.setdefault(self.site,[]).append(s.start)
                return np.full(s.stop-s.start,g.flat[self.site] and self.site!=gate,bool)
        d,k,b,f,t = verify(g,c,[Track(i) for i in range(81)],20,True)
        self.assertEqual((d,t),(0,2))
        self.assertEqual(seen[gate],[0,hit(np.zeros(750),False,6)])
        self.assertEqual(k,len(seen))

    def test_archives(self):
        out = StringIO()
        with np.load(ROOT/'records.npz') as records,redirect_stdout(out):
            for case in CASES:
                for key,a in simulate(case,6).items():
                    data = records[key]
                    np.testing.assert_array_equal(data[:len(a)],a)
                    self.assertTrue((data[:,5::5]<=int(key[len(case):])).all())
                    self.assertTrue((data[:,6::5]<=750).all())
                    self.assertTrue((data[:,8::5]<=3).all())
                    report(key,data)
        self.assertEqual(out.getvalue(),(ROOT/'results.txt').read_text())
        out = StringIO()
        with np.load(ROOT/'follow.npz') as records,redirect_stdout(out):
            a,b = records['pruning'],records['scale']
            np.testing.assert_array_equal(a[:10],run(9,10))
            np.testing.assert_array_equal(b[:10],run(31,10))
            self.assertTrue((a[:,11]<=a[:,6]).all())
            follow_report(a,b)
        self.assertEqual(out.getvalue(),(ROOT/'follow.txt').read_text())

    def test_pruning_counterexample(self):
        from .follow import prune
        grid = np.zeros((7,7),bool)
        grid.flat[[2,8,10,15,17,18,19,22,25,27,29,34,37,38,39,41,47]] = True
        self.assertEqual(len(prune(grid).sites),17)
        self.assertEqual(len(plan(grid).sites),16)
        self.assertEqual(minimum_sites(grid),16)
