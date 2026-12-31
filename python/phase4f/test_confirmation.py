"""Sharpness check on independent target bits and exact replay inclusion."""
import csv
import gzip
import unittest
from functools import lru_cache
from itertools import product
from .study import ROOT, MODES, policy
from .robust import Certificates


def can_read(n,budget):
    # For each possible bit vector, keep the mismatches so far (2 = excluded).
    @lru_cache(None)
    def possible(costs,left):
        if sum(x<=1 for x in costs)<=1:
            return True
        if not left:
            return False
        return any(all(possible(tuple(min(2,c+(((w>>i)&1)!=b))
                                       for w,c in enumerate(costs)),left-1)
                       for b in (0,1)) for i in range(n))
    return possible((0,)*(1<<n),budget)


class Confirmation(unittest.TestCase):
    def test_budget(self):
        for n in range(1,5):
            self.assertFalse(can_read(n,2*n))
            self.assertTrue(can_read(n,2*n+1))

    def test_independent(self):
        z = Certificates([4,8,1,2],12,3,12,3)
        for a,b in product((0,1),repeat=2):
            truth = {4:a,8:b}
            for error in range(6):
                h = policy(z,'confirm',lambda v,j: truth[v] ^ (error==j))
                self.assertEqual(z.bounds(h),(a+2*b,)*2)

    def test_ledger(self):
        clean = {}
        checks = 0
        with gzip.open(ROOT/'histories.csv.gz','rt') as f:
            for r in csv.DictReader(f):
                if r['strategy']!='confirm' or r['error']=='double':
                    continue
                key = r['region'],r['area'],r['hidden'],r['label']
                if r['error']=='0':
                    clean[key] = r
                else:
                    for mode in MODES:
                        for suffix in ('_yes','_no'):
                            k = mode+suffix
                            self.assertFalse(int(clean[key][k],16) & ~int(r[k],16))
                    checks += 1
        self.assertEqual((len(clean),checks),(643,3215))


if __name__=='__main__':
    unittest.main()
