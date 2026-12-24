import itertools as it
import unittest
import numpy as np
from scipy.stats import binom
from voidbench.topology import diagram
from voidbench_v02.methods import select
from .calibration import rank,limit,simulate,scan,FAMILIES
from .ceiling import lower_rank,bound


class Research(unittest.TestCase):
    def test_topological_twins(self):
        counts=[]
        for center in (1.,2.):
            field=np.full((3,3),2.)
            field[1,1]=center
            np.testing.assert_allclose(field*(1/field),1.)
            counts.append(sum(b.dim==1 and b.birth<=-1.5<b.death for b in diagram(-field)))
        self.assertEqual(counts,[1,0])

    def test_rank_directions(self):
        for n in [1,20,100,2000,3000]:
            k=rank(n,.05,.025)
            j=lower_rank(n,.05,.025)
            self.assertLessEqual(binom.sf(k-1,n,.95),.025)
            self.assertGreater(binom.sf(k-2,n,.95),.025)
            self.assertLessEqual(binom.cdf(j-1,n,.95),.025)
            self.assertLessEqual(j,k)

    def test_ties(self):
        x=np.ones((2,2000))
        _,t=limit(x)
        self.assertFalse((x>max(t)).any())
        self.assertTrue((x>=max(t)).all())
        self.assertEqual(bound(x[0],x)[2],0.)

    def test_small(self):
        self.assertTrue(np.isinf(limit([[1,2]])[1]).all())
        self.assertEqual(bound(np.ones(1),np.ones(2),alpha=.99)[3],1.)
        with self.assertRaises(ValueError):
            limit([[np.nan]])

    def test_scan_equivalence(self):
        for f in FAMILIES:
            for i in range(4):
                y,e,_,rng=simulate(f,i,314)
                self.assertEqual(scan(y,e),round(select(y,e,rng)[1],8))

    def test_balanced_oracle(self):
        for k,b,s in it.product(range(2,5),range(1,7),(.1,.85,1.)):
            q,r=divmod(b,k)
            optimum=1-((k-r)*(1-s)**q+r*(1-s)**(q+1))/k
            enum=max(1-sum((1-s)**v for v in x)/k for x in it.product(range(b+1),repeat=k) if sum(x)==b)
            self.assertAlmostEqual(optimum,enum)

    def test_adaptive_tree(self):
        # Correlated visits via a shared hidden target. All possible depth-three policies.
        for policy in it.product(range(2),repeat=7):
            fixed=[policy[j] for j in (0,1,3)]
            for target in [0,1]:
                def success(node):
                    if node>=7:
                        return 0.
                    p=.85 if policy[node]==target else 0.
                    return p+(1-p)*success(2*node+1)
                self.assertAlmostEqual(success(0),1-.15**fixed.count(target))
