"""Selectors operate on observed states only."""
from itertools import combinations
import numpy as np
from phase3q.policies import singles, bits


def unknown(f, states, u):
    return [(f(p|u)^f(p)) & e for p,e in states]


def count(masks, group=-1):
    return sum((v & group).bit_count() for v in masks)


def choose(f, states, u, degree, costs, remaining, rule, remote):
    candidates = [x for x in singles(u) if costs[x] <= remaining]
    if not candidates:
        return None
    focus = remote if rule=='weighted' else 0
    base = [(p,p|u,e,f(p),f(p|u)) for p,e in states if (f(p)^f(p|u)) & e]

    def extremes(mask):
        score = 0
        for p,upper,e,lo,hi in base:
            for v in ((f(p|mask)^lo)&e, (f(upper^mask)^hi)&e):
                score += v.bit_count()+2*(v&focus).bit_count()
        return score

    scores = {x:extremes(x) for x in candidates}
    def key(x):
        scale = costs[x] if rule in ('ratio','weighted') else 1
        return (-scores[x]/scale,-degree[x.bit_length()-1],x)
    candidates.sort(key=key)
    if rule=='pair' and remaining>=2 and len(candidates)>=2:
        # Four equiprobable outcomes. The mixed outcomes together contribute
        # both singleton scores. The two extreme outcomes supply the rest.
        return max(combinations(candidates,2),
                   key=lambda ab:scores[ab[0]]+scores[ab[1]]+extremes(ab[0]|ab[1]))[0]
    return candidates[0]


def plan(f, states, u, degree, observe, rule='gain', costs=None, budget=5, remote=0):
    if costs is None:
        costs = dict.fromkeys(singles(u),1)
    if rule=='pair' and any(c!=1 for c in costs.values()):
        raise ValueError('pair policy requires unit costs')
    initial = unknown(f,states,u)
    current = initial
    visits = []
    spent = 0
    while any(current) and spent<budget:
        x = choose(f,states,u,degree,costs,budget-spent,rule,remote)
        if x is None:
            break
        visits.append(x)
        spent += costs[x]
        states = [(p | (x if v else 0),e) for (p,e),v in zip(states,observe(x),strict=True)]
        u ^= x
        current = unknown(f,states,u)
    return [count(initial)-count(current),count(initial,remote)-count(current,remote),
            spent,len(visits)],visits


def compare_cost(f, states, u, degree, observe, d, minutes, keep):
    n = len(d)
    remote = bits(np.argsort(np.partition(d,1,axis=1)[:,1],kind='stable')[::-1][:(n+3)//4])
    masks = unknown(f,states,u)
    costs = {x:30+2*minutes[x.bit_length()-1,keep].min() for x in singles(u)}
    for rule in ('gain','ratio','weighted'):
        result,_ = plan(f,states,u,degree,observe,rule,costs,240,remote)
        yield rule,[count(masks),count(masks,remote),*result]


def certificate(f,p,u,inspected,tolerant):
    lo,hi = f(p),f(p|u)
    if tolerant:
        for x in singles(inspected):
            lo &= f(p^x)
            hi |= f((p^x)|u)
    return lo,hi


def stress(f,states,hidden,truth,visits,rng):
    inspected = sum(visits)
    index = int(rng.integers(len(visits)*len(states)))
    row,site = divmod(index,len(visits))
    scores = np.zeros((2,2),int)
    for i,((p,e),y,m) in enumerate(zip(states,truth,unknown(f,states,hidden))):
        reported = (p | (y & inspected)) ^ (visits[site] if i==row else 0)
        for j in range(2):
            lo,hi = certificate(f,reported,hidden^inspected,inspected,j)
            settled = m & ~(lo^hi)
            scores[j] += [settled.bit_count(),((lo^f(y))&settled).bit_count()]
    assert scores[1,1]==0
    return scores.ravel()
