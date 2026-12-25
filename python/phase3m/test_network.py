import contextlib
from io import StringIO
from itertools import product
from pathlib import Path
import tempfile
import unittest
import numpy as np
from scipy.sparse.csgraph import connected_components
from .study import load
from .study import analyse,labels,POLICIES,GRAPHS
from .network import geometry,graph,query,cut_size,shortest
from .diagnostic import run

ADJ = ((1,2),(0,3,4),(0,4),(1,5),(1,2,5),(3,4))
RIM = {5}


def independent(y):
    arr = np.zeros((6,6),bool)
    for i,neighbours in enumerate(ADJ):
        arr[i,list(neighbours)] = True
    groups = connected_components(arr&np.outer(y,y),directed=False)[1]
    return int(groups[0]==groups[5])


class Tests(unittest.TestCase):
    def test_extremes_and_certificate_sizes(self):
        for vals in product((-1,0,1),repeat=5):
            a = np.array((1,)+vals)
            unknown = np.flatnonzero(a<0)
            completions = []
            for values in product((0,1),repeat=len(unknown)):
                b = a.copy()
                b[unknown] = values
                completions.append((independent(b),sum(values),len(values)-sum(values)))
            possible = {x[0] for x in completions}
            d = labels(ADJ,RIM,a[None],[(0,0)])[0]
            self.assertEqual(d,next(iter(possible)) if len(possible)==1 else -1)
            if d==-1:
                p = shortest(ADJ,RIM,0,a,np.ones(6))
                self.assertEqual(sum(a[i]<0 for i in p),min(s for y,s,t in completions if y))
                self.assertEqual(cut_size(ADJ,RIM,0,a),min(t for y,s,t in completions if not y))

    def test_decisions_budget_and_no_duplicate_visits(self):
        for vals in product((0,1),repeat=5):
            y = np.array((1,)+vals)
            costs = np.array([0.,3.,2.,4.,1.,2.])
            for policy in POLICIES:
                for limit,km in [(0,0),(2,100),(5,7),(5,100)]:
                    seen = []
                    def reveal(i):
                        self.assertNotIn(i,seen)
                        self.assertNotEqual(i,0)
                        seen.append(i)
                        return y[i]
                    d,k,cost = query(ADJ,RIM,0,costs,reveal,policy,limit,km)
                    self.assertEqual(k,len(seen))
                    self.assertEqual(cost,sum(costs[seen]))
                    self.assertLessEqual(k,limit)
                    self.assertLessEqual(cost,km)
                    if d>=0 or (limit,km)==(5,100):
                        self.assertEqual(d,independent(y))
                    if d>=0:
                        for v in (0,1):
                            b = np.full(6,v)
                            b[0] = 1
                            b[seen] = y[seen]
                            self.assertEqual(d,independent(b))

    def test_geography(self):
        coords = np.array([[0,0],[1,0],[0,1],[1,1],[.4,.6]])
        x,d,rim = geometry(coords)
        self.assertEqual(rim,{0,1,2,3})
        self.assertAlmostEqual(d[0,1],111.19508,places=4)
        for k in (*GRAPHS[:2],'D'):
            a = graph(x,d,k)
            for i,neighbours in enumerate(a):
                self.assertNotIn(i,neighbours)
                self.assertTrue(all(i in a[j] for j in neighbours))

    def test_digest(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'changed.json'
            p.write_text('{}')
            with self.assertRaises(ValueError):
                load(p)


def replay(path):
    source = load(path)
    for fn,name in [(analyse,'results.txt'),(run,'diagnostic.txt')]:
        out = StringIO()
        with contextlib.redirect_stdout(out):
            fn(*source)
        if out.getvalue()!=Path(__file__).with_name(name).read_text():
            raise AssertionError(name)
        print(name,'matches')


if __name__=='__main__':
    import sys
    replay(sys.argv[1] if len(sys.argv)>1 else None)
