"""Sensitivity frontier for one marked cell using a minimax escape path."""
from heapq import heappush, heappop
import numpy as np
from .bounds import CUT,cp


def critical(q):
    q=np.asarray(q,float)
    if not np.all((q>=0)&(q<=1)):
        raise ValueError('invalid probability')
    with np.errstate(divide='ignore'):
        return q*(1-CUT)/((1-q)*CUT)


def barrier(weights):
    """Minimum worst vertex on a centre-to-edge path, excluding the centre."""
    w=np.asarray(weights,float)
    n=len(w)
    if n<3 or w.shape!=(n,n) or n%2!=1 or np.isnan(w).any() or (w<0).any():
        raise ValueError('expected odd square of nonnegative costs')
    root=(n//2,n//2)
    best={root:0.}
    prev={}
    queue=[(0.,root)]
    while queue:
        cost,v=heappop(queue)
        if cost>best[v]:
            continue
        i,j=v
        if min(i,j)==0 or max(i,j)==n-1:
            path=[v]
            while path[-1]!=root:
                path.append(prev[path[-1]])
            return cost,path[::-1]
        for u in ((i-1,j),(i+1,j),(i,j-1),(i,j+1)):
            new=max(cost,w[u])
            if u not in best or new<best[u]:
                best[u]=new
                prev[u]=v
                heappush(queue,(new,u))


def classify(qlo,qhi,l,h,shared=False):
    if not 0<l<=h or np.any(qlo>qhi):
        raise ValueError('invalid interval')
    a,b=critical(qlo),critical(qhi)
    c=len(a)//2
    lower,_=barrier(a)
    upper,path=barrier(b)
    forced=b[c,c]<=l and lower>h
    possible=a[c,c]<=h and upper>(max(l,a[c,c]) if shared else l)
    return (1 if forced else -1 if possible else 0),path


def example():
    q=np.full((7,7),.125)
    print('uniform observed missed fraction 1/8')
    print('centre critical ratio and barrier',critical(q)[3,3],barrier(critical(q))[0])
    for shared in (False,True):
        print('shared selection',shared,'decision and path',classify(q,q,1/7,1.,shared))
    for n in (200,1000):
        lo,hi=cp(n)
        print('n',n,'q=1/8 at every site, critical interval',critical(lo[n//8]),critical(hi[n//8]))
    print('prior missing mass probabilities for p=.5 and posterior under hidden equivalence')
    for prior in (.01,.5,.99):
        print(prior,prior,'posterior expected missed fraction',.125+.375*prior)


if __name__=='__main__':
    example()
