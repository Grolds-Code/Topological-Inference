import unittest
import numpy as np
from voidbench.topology import diagram
from .methods import lifetimes, spans, select
from .study import simulate, FAMILIES, trial
from .analysis import score, contrast


class Checks(unittest.TestCase):
    def test_dual(self):
        rng = np.random.default_rng(14)
        for _ in range(80):
            a = rng.permutation(36).reshape(6,6)
            for ext in (True,False):
                z = -a if ext else np.pad(-a,1,constant_values=-36)
                bars = sorted((int(-b.death),int(-b.birth)) for b in diagram(z)
                              if b.dim==1 and b.birth != -36)
                dual = sorted((a.flat[i],a.flat[i]+p) for i,p in lifetimes(a,ext).items())
                self.assertEqual(bars,dual)

    def test_border(self):
        a = np.array([[0,5,1],[5,5,5],[5,5,5]])
        self.assertEqual(lifetimes(a),{2:4})
        self.assertEqual(lifetimes(a,True),{})

    def test_flat(self):
        self.assertEqual(lifetimes(np.ones((3,3))),{})

    def test_zigzag(self):
        a = np.eye(5,dtype=bool)
        b = np.fliplr(a)
        self.assertEqual(spans(a,b)[0],1)
        self.assertEqual(spans(a,~np.ones_like(a))[0],0)
        x = np.zeros_like(a)
        x[0,0] = x[-1,-1] = True
        self.assertEqual(spans(x,x)[0],2)

    def test_matched(self):
        for i in range(6):
            for f in FAMILIES:
                row = trial((f,i,99))
                self.assertEqual(row,trial((f,i,99)))
                self.assertEqual(row[12],row[14])
                self.assertTrue(set(row[-10:])<={0,1,2,3,4,6})

    def test_closed_form(self):
        np.testing.assert_allclose(score(np.array([0,1,2,3,4,6])),[0,.425,.48875,.425,.85,.48875])
        with self.assertRaises(ValueError):
            score(np.array([8]))
        np.testing.assert_allclose(contrast(np.ones((4,5))),[1,1,1])

    def test_flat_budget(self):
        y = np.ones((3,15,15))
        p,_,k = select(y,y,np.random.default_rng(12))
        self.assertEqual(k,0)
        self.assertTrue((p[:,0]!=p[:,1]).all())

    def test_relative_quotient(self):
        from .relative import relative_intervals
        r = np.random.default_rng(20)
        for _ in range(100):
            z = r.integers(0,10,(7,7))
            direct = relative_intervals(z)
            dual = sorted((-z.flat[j]-v,-z.flat[j]) for j,v in lifetimes(z).items())
            self.assertEqual(direct,dual)

    def test_world_swap(self):
        for f in FAMILIES:
            c = np.array(trial((f,6,99))[-10:])
            np.testing.assert_allclose(score(c),score((c%3)*3+c//3))
