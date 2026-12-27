"""Exhaustive world comparison, using transitive closure independent of floods."""
from itertools import product,combinations
import unittest
import numpy as np
from phase3q.policies import bits
from .boundary import encode,inspect


def subsets(m):
    x = m
    while True:
        yield x
        if x==0:
            return
        x = (x-1)&m


def closed(g,open_set):
    rows = [(v | 1<<i)&open_set if open_set>>i&1 else 0 for i,v in enumerate(g)]
    for k,r in enumerate(rows):
        for j,v in enumerate(rows):
            if v>>k&1:
                rows[j] |= r
    return rows


def verify(g,p,u,q,targets,closures):
    worlds = {sum(1<<i for i,v in enumerate(rows) if v & targets)&q for rows in closures}
    low,high = min(worlds,key=int.bit_count),max(worlds,key=int.bit_count)
    ids = [1<<i for i in range(len(g)) if q>>i&1]
    pairs = [x|y for x,y in combinations(ids,2)]
    def valid(v):
        return all(any((w^v)&pair==0 for w in worlds) for pair in pairs)
    possible = {low|v for v in subsets(high^low) if valid(low|v)}
    a,c,witness,_ = inspect(g,targets,p,u,q)
    assert (witness is None)==(worlds==possible)
    assert witness is None or witness in possible-worlds
    assert (worlds==possible)==all(x&y in worlds for x in worlds for y in worlds)
    for v in subsets(high^low):
        z = v|low
        expected = 'ok' if z in worlds else ('higher' if z in possible else 'pair')
        assert inspect(g,targets,p,u,q,z)[3]==expected


class Structural(unittest.TestCase):
    def test_four(self):
        for mask in range(64):
            g = [0]*4
            for k,(i,j) in enumerate(combinations(range(4),2)):
                if mask>>k&1:
                    g[i] |= 1<<j
                    g[j] |= 1<<i
            all_rows = [closed(g,i) for i in range(16)]
            for state in product(range(4),repeat=4):
                p = bits(i for i,x in enumerate(state) if x>=2)
                u = bits(i for i,x in enumerate(state) if x==1)
                q = bits(i for i,x in enumerate(state) if x==3)
                rows = [all_rows[p|x] for x in subsets(u)]
                for t in range(16):
                    verify(g,p,u,q,t,rows)

    def test_random(self):
        rng = np.random.default_rng(4617)
        for _ in range(750):
            n = int(rng.integers(5,11))
            m = np.triu(rng.random((n,n))<rng.uniform(.1,.6),1)
            g = encode([np.flatnonzero(r) for r in m|m.T])
            state = rng.integers(0,4,n)
            p,u,q,t = [bits(np.flatnonzero(v)) for v in
                       (state>=2,state==1,state==3,rng.random(n)<.25)]
            verify(g,p,u,q,t,[closed(g,p|x) for x in subsets(u)])

    def test_fixed_tree_different_targets(self):
        # Edges 0--1--3, 0--2--4. Hidden 1,2 are also possible targets.
        g = encode([[1,2],[0,3],[0,4],[1],[2]])
        verify(g,25,6,25,6,[closed(g,25|x) for x in subsets(6)])
        self.assertEqual(inspect(g,6,25,6,25,1)[3],'higher')
        self.assertIsNone(inspect(g,2,25,6,25)[2])
        self.assertIsNone(inspect(g,6,25,6,9)[2])
