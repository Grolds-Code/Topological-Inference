"""Literal small-world reference, independent of the endpoint and bridge shortcuts."""
from itertools import combinations, product
from random import Random
import unittest
from .robust import Certificates
from .study import MODES, policy


def graph(n, edges):
    rows = [0]*n
    for i,j in edges:
        rows[i] |= 1<<j
        rows[j] |= 1<<i
    return rows


def brute(z, history):
    n = len(z.g)
    edges = {(i,j) for i,j in combinations(range(n),2) if z.g[i] & (1<<j)}
    variants = [(edges,0)]
    for i,j in combinations(range(n),2):
        kind = 1 if (i,j) in edges or z.g[i] & z.g[j] else 2
        variants.append((edges ^ {(i,j)},kind))
    results = [[z.q,0] for _ in MODES]
    count = 0
    for x in range(1<<n):
        if x & ~z.d or sum(bool(x & v)!=b for v,b in history)>1:
            continue
        count += 1
        active = {i for i in range(n) if (z.p|x) & (1<<i)}
        for links,kind in variants:
            reached = {i for i in active if z.t & (1<<i)}
            for _ in range(n):
                for i,j in links:
                    if i in active and j in active and (i in reached or j in reached):
                        reached.update((i,j))
            answer = sum(1<<i for i in reached) & z.q
            for k in range(kind,3):
                results[k][0] &= answer
                results[k][1] |= answer
    if count == 0:
        raise ValueError('infeasible')
    return list(map(tuple,results))


class Check(unittest.TestCase):
    def compare(self,z,h):
        expected = brute(z,h)
        self.assertEqual(expected,[z.bounds(h,m) for m in MODES],(z.g,z.t,z.p,z.d,z.q,h))

    def test_all_edges_four_sites(self):
        edges = list(combinations(range(4),2))
        for flags in product([0,1],repeat=6):
            g = graph(4,[e for e,b in zip(edges,flags) if b])
            for t in range(16):
                z = Certificates(g,t,3,12,3)
                for h in ([],[(4,1),(8,0)],[(4,0),(4,1),(8,1)],[(8,1),(8,1)]):
                    self.compare(z,h)

    def test_seeded(self):
        rng = Random(46131)
        for _ in range(1000):
            n = rng.randint(3,8)
            g = graph(n,[e for e in combinations(range(n),2) if rng.random()<.35])
            mask = 1<<n
            p = rng.randrange(1,mask-1)
            d = rng.randrange(mask) & ~p
            z = Certificates(g,rng.randrange(mask),p,d,rng.randrange(mask)&p)
            v = [1<<i for i in range(n) if d & (1<<i)]
            truth = rng.randrange(mask)
            bad = rng.randrange(6)
            h = [(x,int(bool(truth & x) ^ (i==bad))) for i,x in
                 enumerate(rng.choices(v,k=5))] if v else []
            self.compare(z,h)

    def test_consistency(self):
        z = Certificates(graph(3,[(0,1),(0,2)]),6,1,6,1)
        self.assertEqual(z.bounds([(2,1)]),z.bounds([]))
        self.assertEqual(z.bounds([(2,1),(2,1)]),(1,1))
        self.assertEqual(z.bounds([(2,1),(4,1)]),(1,1))
        self.assertEqual(z.bounds([(2,1),(4,1)],'local'),(0,1))
        with self.assertRaises(ValueError):
            z.bounds([(2,0),(2,0),(2,1),(2,1)])
        with self.assertRaises(ValueError):
            z.bounds([(1,0)])
        with self.assertRaises(ValueError):
            Certificates((2,0),2,1,2,1)

    def test_protocol(self):
        z = Certificates(graph(4,[(0,1),(0,2),(0,3)]),14,1,14,1)
        for error in range(6):
            h = policy(z,'confirm',lambda v,i:int(i==error))
            self.assertEqual(len(h),5)
            if error in (1,2):
                self.assertEqual([v for v,_ in h],[2,2,2,4,8])
            if error==4:
                self.assertEqual([v for v,_ in h],[2,2,4,4,4])


if __name__=='__main__':
    unittest.main()
