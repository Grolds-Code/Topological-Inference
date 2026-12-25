"""Simultaneous bounds on a location-dependent odds correction."""
from functools import lru_cache
import numpy as np
from scipy.special import expit,logit
from scipy.stats import beta
from phase3d.bounds import decide


@lru_cache(None)
def bands(n,k):
    if n<1 or k<1:
        raise ValueError('positive sample and family sizes required')
    x = np.arange(n+1)
    a = .025/(2*k)
    return (np.r_[0.,beta.ppf(a,x[1:],n-x[1:]+1)],
            np.r_[beta.isf(a,x[:-1]+1,n-x[:-1]),1.])


def bounds(x,n):
    x = np.asarray(x)
    if x.ndim!=2 or x.dtype.kind not in 'iu' or (x<0).any() or (x>n).any():
        raise ValueError('expected integer counts by map and site')
    return tuple(v[x] for v in bands(n,x.shape[1]))


def classify(lo,hi):
    n = int(np.sqrt(lo.shape[1]))
    bad = (lo>hi).any(axis=1)
    return np.where(bad,-1,decide(np.minimum(lo,hi).reshape(-1,n,n),hi.reshape(-1,n,n)))


def calibrate(q,sites,external,L):
    """q and external are pairs of simultaneous probability bounds.

    sites contains one row of distinct zero-based anchor indices per map.
    L bounds correction changes per four-neighbour edge.
    """
    qlo,qhi = q
    plo,phi = external
    n = int(np.sqrt(qlo.shape[1]))
    if (n*n!=qlo.shape[1] or n%2!=1 or not np.isfinite(L) or L<0 or
        sites.shape!=plo.shape or sites.shape[0]!=len(qlo) or sites.dtype.kind not in 'iu'
        or sites.shape[1]==0 or (sites<0).any() or (sites>=n*n).any()
        or (np.diff(np.sort(sites,axis=1),axis=1)==0).any()):
        raise ValueError('invalid geometry, anchors or drift')
    for low,high in (q,external):
        if low.shape!=high.shape or not ((0<=low)&(low<high)&(high<=1)).all():
            raise ValueError('finite nonsingular probability intervals required')
    ix = np.arange(len(sites))[:,None]
    ql,qh = logit(qlo),logit(qhi)
    bl = logit(plo)-qh[ix,sites]
    bh = logit(phi)-ql[ix,sites]
    j = np.arange(n*n)
    a = sites[:,:,None]
    radius = L*(abs(a//n-j//n)+abs(a%n-j%n))
    lower = (bl[:,:,None]-radius).max(axis=1)
    upper = (bh[:,:,None]+radius).min(axis=1)
    conflict = (lower>upper).any(axis=1)
    lo = expit(ql+lower)
    hi = expit(qh+upper)
    lo[ix,sites] = np.maximum(lo[ix,sites],plo)
    hi[ix,sites] = np.minimum(hi[ix,sites],phi)
    conflict |= (lo>hi).any(axis=1)
    return np.where(conflict,-1,classify(lo,hi)),conflict
