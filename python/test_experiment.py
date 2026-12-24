import unittest
import numpy as np
from experiment import accuracy, minima, select, WORLDS, trial

class Controls(unittest.TestCase):
    def test_products(self):
        self.assertEqual([a*p for a,p in WORLDS.values()],[20,5,5,5])
    def test_accuracy(self):
        self.assertAlmostEqual(accuracy(0),1/3)
        self.assertAlmostEqual(accuracy(1),.625)
        self.assertTrue(all(accuracy(n+1)>=accuracy(n)-1e-12 for n in range(50)))
    def test_saddle(self):
        self.assertEqual(minima(np.array([[0,4,1]])),[(np.inf,0),(3,2)])
    def test_diagonal(self):
        self.assertEqual(minima(np.array([[0,3],[3,1]])),[(np.inf,0),(2,3)])
    def test_plateau(self):
        self.assertEqual(minima(np.ones((4,4))),[(np.inf,0)])
    def test_budget(self):
        rng=np.random.default_rng(1)
        for y in [np.ones((25,25)),rng.poisson(20,(25,25))]:
            for pair in select(y,rng).values():
                self.assertEqual(len(set(pair)),2)
                self.assertTrue(all(0<=i<625 for i in pair))
    def test_repeat(self):
        self.assertEqual(*[trial(np.random.default_rng(4),2,.25) for _ in range(2)])
