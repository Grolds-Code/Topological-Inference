"""Run from python/ with python -m phase3g.study."""
from functools import lru_cache
from math import log
from pathlib import Path

import numpy as np
from scipy.stats import beta
from phase3d.bounds import enclosed
from phase3f.verify import propose, verify

ROOT = Path(__file__).parent
CASES = ('primary','replication','near','blind_scout','shared','large')
METHODS = ('routine','uniform','uncertain','adaptive')
A, B = log(.50/.125), log(.50/.875)


@lru_cache(None)
def graph(n):
    return tuple(tuple(j for j in (i-n,i+n,i-1,i+1)
                       if 0 <= j < n*n and abs(j%n-i%n) <= 1)
                 for i in range(n*n))


def generate(g, n):
    adj = graph(n)
    inside = {n*n//2}
    size = g.integers(5,15) if n==9 else g.integers(15,31)
    border = set(adj[n*n//2])
    while len(inside)<size:
        eligible = sorted(i for i in border if 2<=i%n<n-2 and 2<=i//n<n-2)
        v = eligible[g.integers(len(eligible))]
        inside.add(v)
        border.update(adj[v])
        border.difference_update(inside)
    high = g.random(n*n)<.1
    high[list(inside)] = False
    high[list(border)] = True
    closed = int(g.integers(2))
    if not closed:
        step = (-n,n,-1,1)[g.integers(4)]
        def position(i):
            return (i//n if abs(step)==n else i%n)*np.sign(step)
        outer = max(map(position,inside))
        options = sorted(i for i in inside if position(i)==outer)
        v = options[g.integers(len(options))]
        while True:
            high[v] = False
            if len(adj[v])<4:
                break
            v += step
    return high, closed


def adaptive(prefix, n):
    # Only inspect the next allowed cumulative count for the current site.
    adj = graph(n)
    centre = n*n//2
    seen = {centre}
    queue = [centre]
    high = np.zeros(n*n,bool)
    used = 0
    for i in queue:
        for m in range(5,51,5):
            if used == 810:
                return high,used
            used += 5
            x = int(prefix[i,m-1])
            score = x*A+(m-x)*B
            if abs(score)>=4:
                break
        high[i] = score>0
        if not high[i]:
            if len(adj[i])<4:
                break
            for j in adj[i]:
                if j not in seen:
                    seen.add(j)
                    queue.append(j)
    return high,used


def spread(prefix, uncertain):
    cells = len(prefix)
    idx = np.arange(cells)
    base = 405 if uncertain else 810
    m = base//cells+(idx<base%cells).astype(int)
    x = prefix[idx,m-1]
    scores = x*A+(m-x)*B
    for _ in range((810-base)//5):
        i = abs(scores).argmin()
        m[i] += 5
        v = int(prefix[i,m[i]-1])
        scores[i] = v*A+(m[i]-v)*B
    return scores>0,int(m.sum())


def trial(case, streams):
    geo,routine,scout,check = streams
    n = 13 if case=='large' else 9
    high,y = generate(geo,n)
    if y != enclosed(high.reshape(1,n,n))[0]:
        raise AssertionError('generator and boundary flood disagree')
    lo,hi = (.28,.32) if case=='near' else (.125,.5)
    p = np.where(high,hi,lo)
    q = np.full_like(p,lo)
    s = q if case in ('blind_scout','shared') else p
    v = q if case=='shared' else p
    first = routine.binomial(200,q)>60
    # Simulate potential observations. Unqueried entries never enter a policy.
    prefix = (scout.random((n*n,410))<s[:,None]).cumsum(axis=1,dtype=np.int16)
    proposals = [(first,0),spread(prefix,False),spread(prefix,True),adaptive(prefix,n)]
    claims = [propose(a.reshape(n,n)) for a,_ in proposals]
    counts = [budget//len(c.sites) for c,budget in zip(claims,[1960,1150,1150,1150])]
    # Common independent increments across policies at the same site.
    requested = {}
    for c,m in zip(claims,counts):
        for i in c.sites:
            requested.setdefault(i,set()).add(m)
    draws = {}
    for i,levels in sorted(requested.items()):
        prev = x = 0
        for m in sorted(levels):
            x += check.binomial(m-prev,v[i])
            draws[i,m] = x
            prev = m
    row = [y]
    for c,m,(_,spent) in zip(claims,counts,proposals):
        d = verify(c,[draws[i,m] for i in c.sites],m)
        row.extend((int(c.enclosed),d,spent,len(c.sites)))
    return row


def simulate(case, size):
    seed = 725031+CASES.index(case)
    streams = tuple(map(np.random.default_rng,np.random.SeedSequence(seed).spawn(4)))
    return np.asarray([trial(case,streams) for _ in range(size)],dtype=np.int16)


def upper(w,n):
    return beta.ppf(.95,w+1,n-w) if w<n else 1.


def report(case,rows):
    y = rows[:,0]
    print(case,len(y),'enclosed',y.sum())
    print('method proposal_correct TP TN wrong abstain wrong/answered mean_draws')
    for i,name in enumerate(METHODS):
        claim,d,spent,k = rows[:,1+4*i:5+4*i].astype(int).T
        w = ((d>=0)&(d!=y)).sum()
        a = (d>=0).sum()
        cost = spent + ((1150 if i else 1960)//k)*k
        assert cost.max()<=1960
        print(name,(claim==y).sum(),((d==1)&(y==1)).sum(),((d==0)&(y==0)).sum(),
              w,len(y)-a,round(w/a,6) if a else 'NA',round(cost.mean(),3))
    positive = rows[y==1]
    delta = (positive[:,14]==1).astype(float)-(positive[:,6]==1)
    margin = 1.96*delta.std(ddof=1)/np.sqrt(len(delta))
    u = upper(w,len(y))
    print('gain, lower, upper, wrong/map upper',*np.round([delta.mean(),delta.mean()-margin,
                                                           delta.mean()+margin,u],7))
    if case in CASES[:2]:
        print('pass',bool(delta.mean()>margin and u<.05))


if __name__=='__main__':
    for case in CASES:
        rows = simulate(case,10000 if case in CASES[:2] else 2000)
        rows.astype('<i2').tofile(ROOT/(case+'.bin'))
        report(case,rows)
