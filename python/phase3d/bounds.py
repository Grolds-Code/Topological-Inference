"""Partial identification with a marked centre. True=high, four-neighbour low paths."""
from functools import lru_cache
import numpy as np
from scipy.ndimage import binary_propagation
from scipy.stats import beta

CUT = .30
STRUCT = np.zeros((3,3,3),bool)
STRUCT[1] = [[0,1,0],[1,1,1],[0,1,0]]


def audit_rate(p,r):
    return r*p/(1-p+r*p)


def invert(q,r):
    if np.any(np.asarray(r)<=0):
        raise ValueError('positive ratio required')
    return q/(q+r*(1-q))


@lru_cache(None)
def cp(n,cells=49):
    x=np.arange(n+1)
    a=.025/cells
    return (np.r_[0.,beta.ppf(a,x[1:],n-x[1:]+1)],
            np.r_[beta.isf(a,x[:-1]+1,n-x[:-1]),1.])


def limits(x,n,rmin=.5,rmax=1.):
    if n<1 or np.any((x<0)|(x>n)) or np.any(np.asarray(rmin)>rmax):
        raise ValueError('invalid audit or bounds')
    l,u=cp(n,x.shape[-1]*x.shape[-2])
    return invert(l[x],rmax),invert(u[x],rmin)


def enclosed(high):
    h=np.asarray(high,bool)
    if h.ndim!=3 or h.shape[1]!=h.shape[2] or h.shape[1]%2!=1:
        raise ValueError('batch of odd square grids required')
    seed=~h
    seed[:,1:-1,1:-1]=False
    reach=binary_propagation(seed,structure=STRUCT,mask=~h)
    c=h.shape[1]//2
    return ~(h[:,c,c]|reach[:,c,c])


def decide(lo,hi):
    """1 enclosure, 0 absence, -1 undecided. Extremes reversed at the centre."""
    if lo.shape!=hi.shape or not np.all((lo>=0)&(lo<=hi)&(hi<=1)):
        raise ValueError('invalid rectangle')
    c=lo.shape[1]//2
    low,high=lo>CUT,hi>CUT
    low[:,c,c],high[:,c,c]=high[:,c,c].copy(),low[:,c,c].copy()
    certain,possible=enclosed(low),enclosed(high)
    return np.where(certain,1,np.where(possible,-1,0))
