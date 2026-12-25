"""Window access is explicit. The caller supplies only the requested square."""
import numpy as np
from phase3f.verify import Claim
from phase3k.study import split,plan


def locate(read,n,scales,cap,require_high=False):
    if (not scales or scales[-1]!=n or list(scales)!=sorted(set(scales))
            or any(w<3 or w%2!=1 for w in scales) or not 0<cap<=n*n):
        raise ValueError('increasing odd centred windows ending at the full side required')
    for w in scales:
        x = np.asarray(read(w))
        if x.shape!=(w,w) or not ((0<=x)&(x<=2000)).all():
            raise ValueError('expected one count out of 2000 per site')
        grid = split(x.reshape(1,-1))[0]
        c = plan(grid)
        if w<n and (len(c.sites)>cap or not (c.enclosed or c.high[0])):
            continue
        if w<n and require_high and not any(h and x.flat[i]>600 for i,h in zip(c.sites,c.high)):
            continue
        pad = (n-w)//2
        ids = tuple(int((i//w+pad)*n+(i%w+pad)) for i in c.sites)
        return Claim(c.enclosed,ids,c.high),w


def pool(x):
    """Three-cell blocks centred at multiples of three from the centre."""
    n = len(x)
    labels = (np.arange(n)-n//2+1)//3
    labels -= labels.min()
    weights = (np.arange(labels.max()+1)[:,None]==labels).astype(float)
    weights /= weights.sum(1,keepdims=True)
    return weights@x@weights.T


def counterexample():
    i,j = np.indices((31,31))
    ring = np.maximum(abs(i-15),abs(j-15))==6
    gap = ring.copy()
    gap[9,15] = False
    gap[8,14] = True
    return ring,gap
