"""Sequential acceptance and contradiction from disjoint local prefixes."""
from functools import lru_cache
import numpy as np
from .placement import plan


@lru_cache(None)
def boundary(high,threshold):
    n = np.arange(1,751)
    rates = (.45,.60) if high else (.10,.20)
    left,right = np.zeros_like(n),n+1
    for _ in range(10):
        x = (left+right)//2
        a,b = [x*np.log(q/.30)+(n-x)*np.log((1-q)/.70) for q in rates]
        passed = np.logaddexp(a,b)>=np.log(2*threshold)
        move = passed==high
        left,right = np.where(move|(left==right),left,x+1),np.where(move,x,right)
    return left if high else left-1


def hit(x,sign,threshold):
    bound = boundary(sign,threshold)[:len(x)]
    passed = x>=bound if sign else x<=bound
    return int(passed.argmax())+1 if passed.any() else len(x)+1


def verify(grid,claim,draws,k,adaptive=False,budget=750):
    """draws[site] provides potential observations indexed by local draw number."""
    if not 1<=budget<=750 or not 1<=k<=grid.size:
        raise ValueError('invalid caps')
    labels = grid.copy()
    visits = {}
    used = 0
    feasible = int(claim is not None and len(claim.sites)<=k)
    attempts = 0
    answer = -1
    for _ in range(3 if adaptive else 1):
        if claim is None or used>=budget or len(set(visits).union(claim.sites))>k:
            break
        attempts += 1
        for i,sign in zip(claim.sites,claim.high):
            if used>=budget:
                break
            start = visits.get(i,0)
            row = draws[i][start:start+budget-used]
            if len(row)!=budget-used:
                raise ValueError('missing potential outcomes')
            x = row.cumsum()
            yes = hit(x,sign,60 if adaptive else 20)
            no = hit(x,not sign,6) if adaptive else len(x)+1
            take = min(len(x),yes,no)
            used += take
            visits[i] = start+take
            if no<yes:
                labels.flat[i] = not sign
                claim = plan(labels)
                break
            if yes>len(x):
                break
        else:
            answer = int(claim.enclosed)
            break
    return answer,len(visits),used,feasible,attempts
