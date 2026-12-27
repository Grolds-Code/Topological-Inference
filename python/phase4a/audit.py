"""Compare conflicts, deterministic tie handling and a separate MILP optimum."""
import csv
from pathlib import Path
import sys
import numpy as np
from phase3n.study import FLAGS, load, geometry, graph
from phase3o.repair import matrix
from phase3p.solve import nearest
from phase3q.study import scenarios
from phase3q.policies import bits, singles
from .flow import distance
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
from itertools import combinations, product

ROOT = Path(__file__).parent


def ids(mask):
    return {x.bit_length()-1 for x in singles(mask)}


def classify(adj, targets, p, u, yes, no):
    """Return conflict type and an inclusion-minimal witness using set traversal."""
    def walk(seeds,allowed):
        seen = allowed.intersection(seeds)
        stack = list(seen)
        for i in stack:
            new = (set(adj[i]) & allowed)-seen
            stack.extend(new)
            seen.update(new)
        return seen

    def blocked(neg):
        region = walk(neg,p)
        excluded = set().union(*(set(adj[i]) & u for i in region))
        return yes-walk(targets,p|(u-excluded))

    pairs = {i:blocked({i}) for i in sorted(no)}
    if any(pairs.values()):
        violation = csr_matrix([[int(j in bad) for j in sorted(yes)] for bad in pairs.values()])
        bound = int((maximum_bipartite_matching(violation)>=0).sum())
        for i in sorted(no):
            both = yes & walk({i},p)
            if both:
                return 'component',min(both),[i],bound
        i = next(i for i in pairs if pairs[i])
        return 'pair',min(pairs[i]),[i],bound
    bad = blocked(no)
    if not bad:
        return 'compatible',None,[],0
    s = min(bad)
    core = set(no)
    for i in sorted(no):
        if s in blocked(core-{i}):
            core.remove(i)
    return 'higher',s,sorted(core),0


def run(areas):
    with (ROOT.parent/'phase3p/affected.csv').open() as f:
        ref = {(r['county'],r['mask'],int(r['draw']),FLAGS.index(r['schedule'])):r
               for r in csv.DictReader(f)}
    rows = []
    cache = {}
    for county,mode,draw,d,keep,flood,degree,states,u,truth in scenarios(areas):
        relevant = [j for j in range(4) if (county,mode,draw,j) in ref]
        if not relevant:
            continue
        if county not in cache:
            x,_,rim = geometry(np.array([r[1] for r in areas[county]]))
            cache[county] = x,rim,graph(x,d,3)
        x,rim,adj = cache[county]
        retained = np.flatnonzero(keep)
        fresh = graph(x[keep],d[keep][:,keep],3)
        from phase3q.policies import flood_factory
        reach = flood_factory(fresh,[i for i,v in enumerate(retained) if v in rim])
        def vector(mask):
            return np.array([bool(mask & (1<<i)) for i in range(len(adj))])
        for j in relevant:
            r = ref[county,mode,draw,j]
            p,e = states[j]
            rebuilt = reach(bits(np.flatnonzero(vector(p)[keep])))
            h = bits(retained[list(ids(rebuilt))])
            q = (flood(p) | (h & flood(p|u))) & e
            yes,no = ids(q),ids(e^q)
            kind,s,core,bound = classify(adj,rim,ids(p),ids(u),yes,no)
            assert kind!='compatible'
            cost = distance(adj,rim,ids(p),ids(u),yes,no)
            assert bound<=cost
            if kind=='higher':
                # Exhaustive hidden-world check using a fresh set traversal.
                outcomes = set()
                for values in product([False,True],repeat=len(ids(u))):
                    active = ids(p) | {i for i,b in zip(sorted(ids(u)),values) if b}
                    connected = set(rim)&active
                    todo = list(connected)
                    while todo:
                        for v in adj[todo.pop()]:
                            if v in active and v not in connected:
                                connected.add(v)
                                todo.append(v)
                    outcomes.add(bits(connected)&e)
                assert all(any((z^q)&bits(pair)==0 for z in outcomes)
                           for pair in combinations(ids(e),2))
                assert all((z^q)&bits([s,*core]) for z in outcomes)
                assert min((z^q).bit_count() for z in outcomes)==cost
            projected,amb,opts = nearest(matrix(adj),rim,vector(p),~keep,vector(e),vector(h))
            assert np.array_equal(projected,vector(q))
            y = vector(flood(truth[j]) & e)
            losses = [(v^y).sum() for v in opts]
            before = y^projected
            after = y^opts[0]
            assert cost==(projected^opts[0]).sum()
            expected = [e.bit_count(),amb.sum(),before.sum(),cost,len(opts),(before&~after).sum(),
                        (~before&after).sum(),losses[0],min(losses),max(losses)]
            assert expected==[int(v) for v in list(r.values())[4:]]
            rows.append([county,mode,draw,FLAGS[j],hex(u),kind,s,' '.join(map(str,core)),cost,bound])
    assert len(rows)==len(ref)==208
    return rows


if __name__=='__main__':
    rows = run(load(sys.argv[1] if len(sys.argv)>1 else None))
    with (ROOT/'conflicts.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow('county mask draw schedule hidden_bits kind yes no flow_distance pair_distance'.split())
        writer.writerows(rows)
    from collections import Counter
    print(len(rows),sum(r[-2] for r in rows),sum(r[-1] for r in rows),Counter(r[5] for r in rows))
    unique = {(r[0],r[3],r[4]):r[5] for r in rows}
    print(len(unique),Counter(unique.values()))
