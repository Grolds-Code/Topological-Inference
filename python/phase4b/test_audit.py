"""Cross-check the production classifier and exercise the scope examples."""
import unittest

from .audit import catalogue, edge, local_extras, parts, subsets
from .boundary import inspect


def answers(rows, p, d, q, targets):
    return frozenset(sum(c & q for c in rows[p | x] if c & targets)
                     for x in subsets(d))


def graph(n, links):
    return sum(edge(i, j) for i, j in links)


class Scope(unittest.TestCase):
    def test_sharp_sizes(self):
        # The centre-only pattern fails, yet every proper restriction passes.
        for r in range(2, 6):
            d = (1 << (r+1))-2
            q = ((1 << (2*r+1))-1) ^ d
            target = 1 << (2*r+1)
            links = [(i, j) for i in range(1, r+1) for j in (0, r+i)]
            for known in (False, True):
                n = 2*r+1+int(known)
                extra = [(i, n-1) for i in range(1, r+1)] if known else []
                rows = parts(n, graph(n, links+extra))
                family = answers(rows, q | (target if known else 0), d, q,
                                 target if known else d)
                self.assertNotIn(1, family)
                for mask in subsets(q):
                    if mask != q:
                        self.assertIn(1 & mask, {mask & w for w in family})

    def test_one_known_target(self):
        # s=0, hidden gateways 1 and 2, leaves 3 and 4, target 5.
        links = [(0, 1), (0, 2), (1, 3), (2, 4), (1, 5), (2, 5)]
        worlds = answers(parts(6, graph(6, links)), 57, 6, 25, 32)
        self.assertEqual(worlds, {0, 9, 17, 25})
        self.assertEqual(local_extras(25, worlds), {1})
        # Promoting the only hidden target must preserve the failure.
        self.assertEqual(worlds, answers(parts(6, graph(6, links)), 25, 38, 25, 32))
        # Altering one edge destroys this particular conflict.
        linked = answers(parts(6, graph(6, links+[(0, 5)])), 57, 6, 25, 32)
        self.assertIn(1, linked)
        self.assertFalse(local_extras(25, linked))

    def test_two_known_targets_on_a_tree(self):
        links = [(0, 1), (0, 2), (1, 3), (2, 4), (1, 5), (2, 6)]
        rows = parts(7, graph(7, links))
        self.assertEqual(local_extras(25, answers(rows, 121, 6, 25, 96)), {1})
        for t in (32, 64):
            self.assertFalse(local_extras(25, answers(rows, 121, 6, 25, t)))

    def test_complete_five_vertex_catalogue(self):
        # All query choices, target sets, and guesses on one representative
        # per graph. Include fixed-closed and fixed-open target cases.
        n = 5
        for g in catalogue(n)[1]:
            rows = parts(n, g)
            adj = tuple(sum(1 << j for j in range(n) if i != j and g & edge(i, j))
                        for i in range(n))
            for p in range(32):
                for d in subsets(31 ^ p):
                    for t in range(32):
                        full = answers(rows, p, d, p, t)
                        for q in subsets(p):
                            family = frozenset(w & q for w in full)
                            extra = local_extras(q, family)
                            lo, hi = min(family, key=int.bit_count), max(family, key=int.bit_count)
                            for guess in subsets(q):
                                a, c, witness, kind = inspect(adj, t, p, d, q, guess)
                                v = lo | (guess & hi)
                                expected = 'ok' if v in family else 'higher' if v in extra else 'pair'
                                if (kind != expected or a != (hi ^ lo).bit_count()
                                        or c != sum(bool(b & (hi ^ lo)) for b in rows[p])
                                        or (witness not in extra if extra else witness is not None)):
                                    self.fail((g, p, d, t, q, guess, family, extra, witness, kind))


if __name__ == '__main__':
    unittest.main()
