"""Post-protocol falsification test for the proposed induced-obstruction theorem."""
from itertools import combinations, permutations, product
from .geography import save
from .test_boundary import subsets,closed
from .boundary import grow
from phase3q.policies import bits


def representatives(n):
    edges = list(combinations(range(n),2))
    index = {e:i for i,e in enumerate(edges)}
    seen = set()
    for m in range(1<<len(edges)):
        if m in seen:
            continue
        active = [(x,y) for i,(x,y) in enumerate(edges) if m>>i&1]
        for perm in permutations(range(n)):
            seen.add(bits(index[tuple(sorted((perm[i],perm[j])))] for i,j in active))
        graph = [0]*n
        for i,j in active:
            graph[i] |= 1<<j
            graph[j] |= 1<<i
        yield graph
    assert len(seen)==1<<len(edges)


def obstruction(graph):
    for n in (5,6):
        for sub in combinations(range(len(graph)),n):
            mask = bits(sub)
            adj = {i:graph[i]&mask for i in sub}
            degrees = sorted(v.bit_count() for v in adj.values())
            if grow(graph,1<<sub[0],mask)[0]!=mask:
                continue
            if degrees==[1,1,2,2,2]:
                return 'P5'
            if degrees==[1,1,2,3,3] or degrees==[1,1,2,2,3,3]:
                core = bits(i for i,v in adj.items() if v.bit_count()>1)
                hubs = [i for i,v in adj.items() if v.bit_count()==3]
                if all((adj[i]&core).bit_count()==2 for i in sub if (1<<i)&core) and adj[hubs[0]]>>hubs[1]&1:
                    return 'bull' if n==5 else 'square'
    return None


def counterexample(g):
    # Independent world enumeration. Test all retained queries together.
    # Forced coordinates and identical component duplicates cannot cause a
    # genuine higher-order conflict with fewer than three open components.
    n = len(g)
    rows = [closed(g,x) for x in range(1<<n)]
    for p in range(1<<n):
        components = set(rows[p])-{0}
        if len(components)<3:
            continue
        for u in subsets(((1<<n)-1)^p):
            if u.bit_count()<2:
                continue
            outcomes = [rows[p|x] for x in subsets(u)]
            for t in subsets(p|u):
                worlds = {sum(1<<i for i in range(n) if reach[i]&t and p>>i&1)
                          for reach in outcomes}
                if any((a&b) not in worlds for a,b in combinations(worlds,2)):
                    return p,u,t
    return None


def main():
    results = []
    for n in range(1,7):
        counts = dict.fromkeys([None,'P5','bull','square'],0)
        for g in representatives(n):
            shape = obstruction(g)
            counter = counterexample(g)
            assert bool(shape)==bool(counter),(g,shape,counter)
            counts[shape] += 1
        print(n,counts)
        results.append([n,sum(counts.values()),*counts.values()])
    save('universal.csv','nodes classes safe first_path first_bull first_square',results)


if __name__=='__main__':
    main()
