"""Offline checks of graph invariants, tables and transport accounting."""
import unittest
from io import StringIO
from contextlib import redirect_stdout
from .study import ROOT,np,csv,geometry,graph,tally,summarize,norm
from .transport import streets,dijkstra
from .replay import links,reach


class Checks(unittest.TestCase):
    def test_names(self):
        self.assertEqual(norm("Murang'a"),'muranga')
        self.assertEqual(norm('Homa Bay'),'homabay')

    def test_delaunay_lift(self):
        rng = np.random.default_rng(8)
        for _ in range(50):
            xy = rng.random((25,2))
            x,d,_ = geometry(xy)
            keep = rng.random(25)>.3
            original = graph(x,d,'D')
            reduced = graph(x[keep],d[keep][:,keep],'D')
            ids = np.flatnonzero(keep)
            m = np.zeros((25,25),bool)
            for i,jj in enumerate(original):
                m[i,list(jj)] = True
            for j,adj in enumerate(reduced):
                for k in adj:
                    if k<=j:
                        continue
                    endpoints = np.isin(np.arange(25),ids[[j,k]])
                    self.assertTrue(reach(m,~keep|endpoints,np.arange(25)==ids[j])[ids[k]])

    def test_radius(self):
        g = np.random.default_rng(75)
        for _ in range(50):
            points = g.random((15,2))
            x,d,rim = geometry(points)
            keep = np.arange(15)%3!=0
            adj = lambda mat:tuple(tuple(np.flatnonzero((a>0)&(a<42))) for a in mat)
            result = tally(adj(d),rim,g.random((5,15))<.5,keep,adj(d[keep][:,keep]),geometry(points[keep])[2])
            self.assertFalse(result[:,[2,5]].any())
            mat = links(d)
            for i,neighbours in enumerate(graph(x,d,3)):
                self.assertEqual(set(np.flatnonzero(mat[i])),set(neighbours))

    def test_road_weights(self):
        rows = [('Paved',[[[36.8,-1.3],[36.8,-1.29]]]),('Unpaved',[[[36.8,-1.29],[36.8,-1.28]]])]
        with redirect_stdout(StringIO()):
            xy,d,t = streets(rows)
        self.assertEqual(len(xy),3)
        self.assertAlmostEqual(dijkstra(t)[0,2],3*dijkstra(d)[0,2])

    def test_published_totals(self):
        with (ROOT/'counts.csv').open() as f:
            reader = csv.reader(f)
            next(reader)
            rows = [r[:4]+list(map(int,r[4:])) for r in reader if r[3]=='all']
        self.assertEqual(len(rows),470)
        with (ROOT/'moran.csv').open() as f:
            stats = [[float(r['permutation_p'])] for r in csv.DictReader(f)]
        out = StringIO()
        with redirect_stdout(out):
            summarize(rows,stats)
        self.assertTrue((ROOT/'results.txt').read_text().endswith(out.getvalue()))
