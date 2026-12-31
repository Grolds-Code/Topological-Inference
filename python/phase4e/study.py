"""Reconstruct the archived fields and simulate information-limited inspections."""
import csv
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
import sys
import numpy as np
from .pack import pack
from phase3n.study import FLAGS, geometry, graph, load
from phase3q.study import scenarios
from phase3q.policies import bits, singles, flood_factory
from phase3r.transfer import counties
from phase4b.boundary import encode, grow, inspect

ROOT = Path(__file__).parent
ARCHIVE = ROOT.parent/'phase4b'


def idx(x):
    return x.bit_length()-1


def read(name):
    with (ARCHIVE/name).open() as f:
        return list(csv.DictReader(f))


def fields(folder):
    expected = {(r['area'], r['mask'], int(r['draw']), r['label'],
                 int(r['hidden_bits'], 16), int(r['structural_yes'], 16))
                for r in read('witnesses.csv') if r['structural_yes']}
    tallies = defaultdict(Counter)
    seen, selected = set(), []
    for region, areas, names in [('Kenya', load(folder), FLAGS),
                                 ('NC', {'NC': counties(folder)}, ['BIR74','BIR79'])]:
        last = None
        for area, mode, draw, d, keep, _, _, states, u, truth in scenarios(areas):
            if area != last:
                x, _, rim = geometry(np.array([r[1] for r in areas[area]]))
                g, t = encode(graph(x, d, 3)), bits(rim)
                last = area
            ids = np.flatnonzero(keep).tolist()
            fresh = flood_factory(graph(x[keep], d[keep][:,keep], 3),
                                  [i for i,j in enumerate(ids) if j in rim])
            for label, (p,q), y in zip(names, states, truth, strict=True):
                if not q:
                    continue
                live = bits(i for i,j in enumerate(ids) if p & (1 << j))
                guess = bits(ids[idx(v)] for v in singles(fresh(live)))
                a, _, witness, kind = inspect(g,t,p,u,q,guess)
                stats = tallies[region,area,mode]
                stats.update(fields=1, ambiguous=int(a>0), structural=int(witness is not None),
                             pair=int(kind=='pair'), higher=int(kind=='higher'))
                if witness is not None:
                    expected.remove((area,mode,draw,label,u,witness))
                    key = region,area,u,label
                    if key not in seen:
                        seen.add(key)
                        price = {v:30+3*float(d[idx(v),keep].min()) for v in singles(u)}
                        selected.append(((region,area,mode,draw,label,hex(u)),g,t,p,u,q,y,price))
    if expected:
        raise ValueError('missing archived witnesses')
    for row in read('regions.csv'):
        stats = tallies.pop((row['region'],row['area'],row['mask']),Counter())
        if any(stats[k]!=int(row[k]) for k in ('fields','ambiguous','structural','pair','higher')):
            raise ValueError((row, stats))
    if tallies:
        raise ValueError('extra fields')
    return selected


def bounds(g,t,p,u,q):
    return grow(g,t,p)[0] & q, grow(g,t,p|u)[0] & q


def sufficient(g,t,p,u,q):
    return inspect(g,t,p,u,q)[2] is None


def rank(g,t,p,u,q,price,rule):
    """All inputs are public at the time of selection."""
    def score(v):
        degree = g[idx(v)].bit_count()
        if rule == 'degree':
            return (-degree, v)
        if rule == 'cheap':
            return (price[v], v)
        safe = gain = 0
        for live in (p, p|v):
            a, _, w, _ = inspect(g,t,live,u^v,q)
            safe += int(w is None)
            gain += initial-a
        scale = price[v] if rule.endswith('_cost') else 1
        return (-safe/scale if rule.startswith('pair') else 0,
                -gain/scale, -degree, v)
    lo, hi = bounds(g,t,p,u,q)
    initial = (hi ^ lo).bit_count()
    return sorted(singles(u), key=score)


def omit(g,v,w):
    rows = list(g)
    rows[idx(v)] &= ~w
    rows[idx(w)] &= ~v
    return tuple(rows)


def run(g,t,p,u,q,y,price,rule,travel=False,order=None,stress='',rng=None):
    original, known, hidden = g,p,u
    actual = grow(g,t,y)[0] & q
    lo,hi = bounds(g,t,p,u,q)
    start = (hi^lo).bit_count()
    if rule == 'frozen':
        order = rank(g,t,p,u,q,price,'pair')
    spent, visits, removed = 0., [], ''
    while u and not sufficient(g,t,p,u,q):
        if (not travel and len(visits)>=5) or (travel and spent>=240):
            break
        ranking = order if order is not None else rank(g,t,p,u,q,price,rule)
        v = next((x for x in ranking if x & u and (not travel or spent+price[x]<=240)),0)
        if not v:
            break
        positive = bool(y & v)
        if not visits and stress=='flip':
            positive = not positive
        if not visits and stress=='edge':
            w = rng.choice(list(singles(g[idx(v)])))
            g = omit(g,v,w)
            removed = str(idx(w))
        visits.append(idx(v))
        spent += price[v]
        u ^= v
        if positive:
            p |= v
    clean = known | (y & (hidden ^ u))
    ok = sufficient(g,t,p,u,q)
    real = sufficient(original,t,clean,u,q)
    lo,hi = bounds(g,t,p,u,q)
    wrong = ((lo & ~actual) | (actual & ~hi)).bit_count()
    a,b = bounds(original,t,clean,u,q)
    settled = start-(a^b).bit_count()
    if not stress and (ok!=real or wrong):
        raise AssertionError('clean replay invalid')
    lost = -1
    if rule=='pair' and not stress and not travel and ok:
        lost = sum(not sufficient(g,t,z,u^x,q) for x in singles(u) for z in (p,p|x))
    return [len(visits),round(spent,6),int(ok),int(real),start,settled,wrong,lost,
            2*u.bit_count(),'-'.join(map(str,visits)),removed]


def main(folder):
    cases = fields(folder)
    print('archive matches',Counter(x[0][0] for x in cases),flush=True)
    perm, edge = Random(45129), Random(45130)
    rows = []
    for key,g,t,p,u,q,y,cost in cases:
        def record(stage,rule,rep=0,**kw):
            out = run(g,t,p,u,q,y,cost,rule,travel=stage=='travel',**kw)
            rows.append([*key,stage,rule,rep,*out])
        for rule in ['pair','frozen','uncertainty','degree']:
            record('unit',rule)
        for rep in range(10):
            ids = list(singles(u))
            perm.shuffle(ids)
            record('unit','random',rep,order=ids)
        for rule in ['pair','pair_cost','cheap','uncertainty_cost']:
            record('travel',rule)
        record('flip','pair',stress='flip')
        record('edge','pair',stress='edge',rng=edge)
    with (ROOT/'replay.csv').open('w',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow('region area mask draw label hidden stage rule rep visits minutes apparent true initial settled wrong lost next_outcomes path omitted_neighbour'.split())
        w.writerows(rows)
    pack()


if __name__=='__main__':
    main(sys.argv[1] if len(sys.argv)>1 else None)
