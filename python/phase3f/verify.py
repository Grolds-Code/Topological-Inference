"""Select once, freeze, then verify using an independent event stream."""
from dataclasses import dataclass
from functools import lru_cache
import numpy as np
from scipy.stats import binom
from phase3d.bounds import CUT


@dataclass(frozen=True)
class Claim:
    enclosed: bool
    sites: tuple
    high: tuple


def propose(grid):
    """Return one deterministic sufficient set of signed site statements."""
    h=np.asarray(grid)
    if h.dtype!=bool or h.ndim!=2 or h.shape[0]!=h.shape[1] or len(h)%2==0:
        raise ValueError('odd square boolean grid required')
    n=len(h)
    center=n*n//2
    if h.flat[center]:
        return Claim(False,(center,),(True,))
    queue=[center]
    parent={center:None}
    frontier=set()
    for v in queue:
        a,b=divmod(v,n)
        if min(a,b)==0 or max(a,b)==n-1:
            path=[]
            while v is not None:
                path.append(v)
                v=parent[v]
            return Claim(False,tuple(reversed(path)),(False,)*len(path))
        for j in (v-n,v-1,v+1,v+n):
            if h.flat[j]:
                frontier.add(j)
            elif j not in parent:
                parent[j]=v
                queue.append(j)
    return Claim(True,(center,*sorted(frontier)),(False,)+(True,)*len(frontier))


@lru_cache(None)
def cutoffs(n,alpha=.05,eps=0.):
    """Low accepted at or below L, high at or above H, robust to eps contamination."""
    if n<1 or not 0<alpha<.5 or not 0<=eps<1:
        raise ValueError('invalid testing design')
    k=np.arange(n+1)
    low=binom.cdf(k,n,(1-eps)*CUT)<=alpha
    high=binom.sf(k-1,n,(1-eps)*CUT+eps)<=alpha
    return int(k[low].max(initial=-1)),int(k[high].min(initial=n+1))


def verify(claim,counts,n,alpha=.05,eps=0.):
    """Return 1 for a verified ring, 0 for verified absence and -1 otherwise."""
    x=np.asarray(counts)
    if x.shape!=(len(claim.sites),) or not np.all((x>=0)&(x<=n)&(x==np.floor(x))):
        raise ValueError('one valid count per selected site required')
    l,h=cutoffs(n,alpha,eps)
    ok=np.where(claim.high,x>=h,x<=l)
    return int(claim.enclosed) if ok.all() else -1


def monitor(x,y,n,alpha=.05):
    """Two independent streams per site, fixed n per stream, map-wise warning."""
    if x.shape!=y.shape or x.ndim!=3 or n<=0:
        raise ValueError('matched map batches required')
    cells=x.shape[1]*x.shape[2]
    threshold=np.sqrt(np.log(2*cells/alpha)/n)
    return np.max(abs(x.astype(float)-y)/n,axis=(1,2))>=threshold
