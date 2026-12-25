import io
import unittest
from contextlib import redirect_stdout
import numpy as np
from .search import counterexample,pool,locate
from .study import ROOT,CASES,simulate,report,enclosed


class Nested(unittest.TestCase):
    def test_equal_block_totals(self):
        a,b = counterexample()
        self.assertEqual(pool(a).shape,(11,11))
        np.testing.assert_array_equal(pool(a),pool(b))
        np.testing.assert_array_equal(enclosed(np.stack([a,b])),[True,False])
        np.testing.assert_allclose(pool(np.ones((31,31))),1)

    def test_early_stop(self):
        i,j = np.indices((9,9))
        h = np.maximum(abs(i-4),abs(j-4))==2
        def read(w):
            self.assertEqual(w,9)
            return np.where(h,1100,200)
        c,w = locate(read,31,(9,17,31),24)
        self.assertEqual(w,9)
        self.assertTrue(c.enclosed)
        self.assertEqual(c.sites[0],480)
        mask = np.zeros((31,31),bool)
        mask.flat[list(c.sites)] = c.high
        self.assertTrue(enclosed(mask[None])[0])

    def test_local_escape_must_expand(self):
        calls = []
        def read(w):
            calls.append(w)
            return np.full((w,w),100)
        c,w = locate(read,31,(9,17,31),24)
        self.assertEqual(calls,[9,17,31])
        self.assertEqual(len(c.sites),15)
        with self.assertRaises(ValueError):
            locate(read,31,(9,17),24)

    def test_certificate_completions(self):
        g = np.random.default_rng(89023)
        for _ in range(120):
            x = np.where(g.random((11,11))<.46,1300,100)
            x[5,5] = g.choice([100,100,100,1300])
            def read(w):
                start = (11-w)//2
                return x[start:start+w,start:start+w]
            c,w = locate(read,11,(5,9,11),18)
            self.assertTrue(w==11 or c.enclosed or c.high[0])
            for value in [True,False]:
                field = np.full((11,11),value)
                field.flat[list(c.sites)] = c.high
                self.assertEqual(enclosed(field[None])[0],c.enclosed)

    def test_archive(self):
        out = io.StringIO()
        with np.load(ROOT/'records.npz') as data,redirect_stdout(out):
            for case in CASES:
                a = data[case]
                self.assertEqual(a.shape,(1000 if case in CASES[:2] else 300,23))
                np.testing.assert_array_equal(a[:6],simulate(case,6))
                self.assertTrue((a[:,4::7]<=(14 if case=='limited' else 24)).all())
                self.assertTrue((a[:,5::7]<=750).all())
                full = a[:,10]==31
                np.testing.assert_array_equal(a[full,2:9],a[full,9:16])
                report(case,a)
        self.assertEqual(out.getvalue(),(ROOT/'results.txt').read_text())

    def test_guarded(self):
        from . import follow
        out = io.StringIO()
        with np.load(ROOT/'follow.npz') as data,redirect_stdout(out):
            for case in ('primary','remote'):
                a = data[case]
                np.testing.assert_array_equal(follow.run(case,5),a[:5])
                self.assertTrue((a[:,12]>=a[:,7]).all())
                follow.report(case,a)
        self.assertEqual(out.getvalue(),(ROOT/'follow.txt').read_text())
