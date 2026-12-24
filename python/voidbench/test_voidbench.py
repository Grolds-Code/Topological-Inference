import unittest
import numpy as np
from scipy.ndimage import label
from .topology import diagram, Bar
from .benchmark import simulate, strategy, FAMILIES


class Tests(unittest.TestCase):
    def test_ring(self):
        z = np.zeros((3,3))
        z[1,1] = 5
        self.assertEqual(diagram(z),[Bar(0,0,np.inf,0),Bar(1,0,5,4)])
        z[0,1] = 5
        self.assertFalse(any(b.dim==1 for b in diagram(z)))

    def test_two_holes(self):
        z = np.zeros((3,5))
        z[1,1],z[1,3] = 3,6
        self.assertEqual(sorted(b.death for b in diagram(z) if b.dim==1),[3,6])

    def test_saddle(self):
        self.assertIn(Bar(0,1,4,2),diagram([[0,4,1]]))

    def test_plateau(self):
        self.assertEqual(len(diagram(np.ones((4,5)))),1)

    def test_invalid(self):
        for a in ([],[[np.nan]],[[np.inf]],[[]]):
            with self.assertRaises(ValueError):
                diagram(a)

    def test_independent_betti_counts(self):
        # Euler characteristic of each planar sublevel complex = beta0 - beta1.
        rng = np.random.default_rng(8)
        for _ in range(50):
            z = rng.integers(0,6,(6,7))
            bars = diagram(z)
            for t in range(6):
                active = z<=t
                components = label(active)[1]
                edges = (active[1:]&active[:-1]).sum()+(active[:,1:]&active[:,:-1]).sum()
                faces = (active[:-1,:-1]&active[1:,:-1]&active[:-1,1:]&active[1:,1:]).sum()
                for dim,expected in enumerate((components,components-active.sum()+edges-faces)):
                    self.assertEqual(sum(b.dim==dim and b.birth<=t<b.death for b in bars),expected)

    def test_budget_and_truth(self):
        for family in FAMILIES:
            y,e,mask,_ = simulate(family,45,2)
            self.assertEqual(mask.any(),family!='clean')
            picks,score,_ = strategy(y,e,np.random.default_rng(2),1.2,5)
            self.assertEqual(picks.shape,(8,2))
            self.assertTrue((picks[:,0]!=picks[:,1]).all())
            self.assertTrue(((picks>=0)&(picks<y.size)).all())
            self.assertGreaterEqual(score,0)

    def test_streams(self):
        y = simulate('disk',0,2)[0]
        np.testing.assert_array_equal(y,simulate('disk',0,2)[0])
        self.assertFalse(np.array_equal(y,simulate('disk',0,0)[0]))
