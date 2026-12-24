import itertools as it
import unittest
import numpy as np
from .engine import solve,evaluate,tree,catalogue,weights
from .study import sequential


def brute(y,p,c):
    # Independent recursion on lists of still plausible worlds.
    w=weights(p)
    def recurse(worlds,available):
        if len({bool(y[i]) for i in worlds})==1:
            return 0.
        def choose(j):
            return sum(w[i] for i in worlds)*c[j]+sum(
                recurse([i for i in worlds if bool(i&(1<<j))==bit],available-{j})
                for bit in (False,True))
        return min(map(choose,available))
    return recurse(list(range(len(w))),set(range(len(p))))


class Checks(unittest.TestCase):
    def test_exhaustive_orders(self):
        p=np.array([.2,.55,.7,.8])
        c=np.array([3,1,4,2])
        for paths in [[3,12],[5,6,12],[1,2,4],[15],[3,7,13],[1],[3,5,9]]:
            y=np.array([any((m&v)==v for v in paths) for m in range(16)])
            _,opt=solve(y,p,c)
            self.assertAlmostEqual(opt[0],brute(y,p,c))
            for j,cast in [(1,list),(2,tuple)]:
                self.assertAlmostEqual(opt[j],min(evaluate(tree(y,cast(order),4),y,p,c)[0]
                                          for order in it.permutations(range(4))))

    def test_strict(self):
        y=np.array([v&3==3 or v&12==12 for v in range(16)])
        _,v=solve(y,np.full(4,.5),np.ones(4))
        self.assertAlmostEqual(v[0],2.625)
        self.assertGreater(v[1],v[0])
        self.assertAlmostEqual(v[2],v[0])

    def test_all_grids(self):
        n=0
        for _,_,_,_,y,p,c in catalogue():
            n+=1
            self.assertTrue(all((y<=y[np.arange(256)|j]).all() for j in 1<<np.arange(8)))
            self.assertAlmostEqual(weights(p).sum(),1)
        self.assertEqual(n,120)

    def test_exact_sample_paths(self):
        for p in (.125,.30,.5):
            expected=np.zeros(3)
            for path in it.product([0,1],repeat=9):
                prob=p**sum(path)*(1-p)**(9-sum(path))
                likelihood=[1.,1.]
                for bit in path:
                    expected[2]+=prob
                    likelihood=[l*(q/.30 if bit else (1-q)/.70)
                                for l,q in zip(likelihood,[.5,.125])]
                    if max(likelihood)>=3.1:
                        expected[np.argmax(likelihood)]+=prob
                        break
            np.testing.assert_allclose(expected,sequential(p,9,3.1))

    def test_threshold(self):
        for p in np.linspace(0,1,31):
            a,b,c=sequential(p)
            if p<=.30:
                self.assertLessEqual(a,1/160+1e-10)
            if p>=.30:
                self.assertLessEqual(b,1/160+1e-10)
            self.assertTrue(1<=c<=200.00001 and a+b<=1+1e-10)

    def test_channel(self):
        y=np.array([False,True])
        p=np.array([.75])
        t=(0,0,1)
        channel=np.array([[.8,.1,5.],[.05,.7,4.]])
        np.testing.assert_allclose(evaluate(t,y,p,np.array([2]),channel),[8.5,.7875,.0625])
