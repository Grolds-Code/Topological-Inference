"""Independent component closure and brute-force finite checks."""
import csv
import unittest
from itertools import combinations, product
import numpy as np
from .repair import ROOT, envelope, witness


def subsets(n):
    for bits in product((False, True), repeat=n):
        yield np.array(bits,dtype=bool)


def closure(g, p):
    m = (g | np.eye(len(g), dtype=bool)) & np.outer(p, p)
    for i in range(len(g)):
        m |= np.outer(m[:, i], m[i])
    return m


def hits(m, targets):
    return m[:, list(targets)].any(axis=1)


def graphs(n):
    pairs = list(combinations(range(n), 2))
    for bits in subsets(len(pairs)):
        g = np.zeros((n, n), bool)
        for (i, j), b in zip(pairs, bits):
            g[i,j] = g[j,i] = b
        yield g


def rows(file):
    with file.open() as f:
        return list(csv.DictReader(f))


class Structural(unittest.TestCase):
    def test_extremes_and_pairs(self):
        # Singleton targets suffice by union, including deleted targets.
        for g in graphs(4):
            for keep in subsets(4):
                k = int(keep.sum())
                lo, hi, _ = envelope(g, keep, set())
                ts = [envelope(g, keep, {v})[2] for v in range(4)]
                bounds = []
                for p in subsets(k):
                    full = np.zeros(4, bool)
                    full[keep] = p
                    a, b = closure(g, full), closure(g, full | ~keep)
                    x, y = closure(lo, p), closure(hi, p)
                    self.assertTrue(np.array_equal(x, a[keep][:, keep]))
                    self.assertTrue(np.array_equal(y, b[keep][:, keep]))
                    for v in range(4):
                        self.assertTrue(np.array_equal(hits(y, ts[v]), b[keep, v]))
                    bounds.append((p, x, y))
                for h in graphs(k):
                    ok = True
                    for p, x, y in bounds:
                        c = closure(h, p)
                        if (x & ~c).any() or (c & ~y).any():
                            ok = False
                            break
                    self.assertEqual(ok, not ((lo & ~h) | (h & ~hi)).any())

    def test_fixed_targets(self):
        for a,b in product(graphs(3),repeat=2):
            for ta,tb in product(subsets(3), repeat=2):
                left, right = set(np.flatnonzero(ta)), set(np.flatnonzero(tb))
                masks = list(subsets(3))
                bad = [hits(closure(a,p),left) & ~hits(closure(b,p),right) for p in masks]
                for s in range(3):
                    w = witness(a,left,b,right,s)
                    options = [set(np.flatnonzero(p)) for p,v in zip(masks,bad) if v[s]]
                    self.assertEqual(w is None, not options)
                    if options:
                        self.assertIn(w,options)

    def test_replay(self):
        old = {(r['county'],r['mask']):r for r in rows(ROOT.parent/'phase3n/counts.csv')
               if r['rule']=='3' and r['schedule']=='all'}
        data = rows(ROOT/'audit.csv')
        self.assertEqual(len(old),94)
        self.assertEqual(len(data),282)
        for r in data:
            ref = old[r['county'],r['mask']]
            for name,source in zip(('queries','impossible','certain','strict_gain','strict_loss'),
                                   ('queries','certainly_separate','certainly_connected',
                                    'new_link_reversals','lost_fixed_rim')):
                self.assertEqual(r[name],ref[source] if r['method']=='rebuilt'
                                 or name in ('queries','impossible','certain') else '0')
            self.assertEqual(int(r['false_yes'])+int(r['false_no']),
                             sum(int(r[k]) for k in ('ambiguous_errors','strict_gain','strict_loss')))

    def test_query_projection(self):
        from .joint import project
        for a,b,c,y in product([False,True],repeat=4):
            if a<=y<=c:
                z = project(np.bool_(a),np.bool_(b),np.bool_(c))
                self.assertEqual(int(b!=y)-int(z!=y),int(b!=z))

    def test_joint(self):
        from .joint import completion
        # States 0 off, 1 hidden, 2 free live, 3 yes, 4 no
        for g in graphs(3):
            for bits in product(range(5), repeat=3):
                z = np.array(bits)
                for t in subsets(3):
                    targets = set(np.flatnonzero(t))
                    ans = completion(g,targets,z>=2,z==1,z==3,z==4)
                    def valid(field):
                        h = hits(closure(g,field),targets)
                        return h[z==3].all() and not h[z==4].any()
                    ok = any(valid((z>=2) | ((z==1)&m)) for m in subsets(3))
                    self.assertEqual(ans is not None,ok)
                    if ok:
                        self.assertTrue(valid(ans))
                        self.assertTrue(np.array_equal(ans[z!=1],z[z!=1]>=2))
