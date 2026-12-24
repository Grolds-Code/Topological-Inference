"""Audit policies. Only reports, proxy exposures and an independent RNG enter."""
from functools import lru_cache
import numpy as np
from scipy.ndimage import gaussian_filter, label, convolve
from scipy.special import gammainc

N = 15
Y,X = np.indices((N,N))
FOOT = np.ones((3,3),int)
NAMES = 'random raw spaced scan depth persistence exterior multiscale zigzag bayes'.split()


@lru_cache(None)
def neighbors(n):
    return [tuple(j*n+k for j in range(max(0,r-1),min(n,r+2))
                  for k in range(max(0,c-1),min(n,c+2)) if (j,k)!=(r,c))
            for r in range(n) for c in range(n)]


def lifetimes(field, exterior=False):
    """Finite H0 lifetimes on closed pixels. Optional permanent outside root."""
    n = field.shape[0]
    if field.shape != (n,n) or not np.isfinite(field).all():
        raise ValueError('finite square field required')
    z = field.ravel().tolist()
    order = sorted(range(n*n),key=z.__getitem__)
    outside = n*n
    z.append(-np.inf)
    parent = [-1]*outside+[outside]
    result = {}
    adj = neighbors(n)
    for v in order:
        parent[v] = v
        a = v
        border = exterior and (v<n or v>=outside-n or v%n in (0,n-1))
        for j in adj[v]+((outside,) if border else ()):
            b = parent[j]
            if b<0:
                continue
            while parent[b]!=b:
                parent[b] = parent[parent[b]]
                b = parent[b]
            if a==b:
                continue
            if z[a]>z[b] or (z[a]==z[b] and a>b):
                a,b = b,a
            if z[b]<z[v]:
                result[b] = z[v]-z[b]
            parent[b] = a
    return result


def spans(left,right):
    """Full-span H0 summands of left -> union <- right, indexed by union components."""
    ids,k = label(left|right,FOOT)
    common = (np.bincount(ids[left],minlength=k+1)>0)&(np.bincount(ids[right],minlength=k+1)>0)
    return int(common.sum()), common[ids]


def distance(i):
    return (X-i%N)**2+(Y-i//N)**2


def select(y,e,rng):
    def ratio(s,t=-1):
        return gaussian_filter(y[t].astype(float),s)/gaussian_filter(e[t],s)
    field = ratio(1)
    z = field.ravel()
    a = int(z.argmin())
    far = int(np.where(distance(a)>=16,field,np.inf).argmin())
    life = lifetimes(field)
    def choose(scores):
        return min(scores,key=lambda i:(-scores[i],i)) if scores else far
    depth = choose({i:-z[i] for i in life})
    ext = lifetimes(field,True)
    ext.pop(a,None)
    # Rank the same secondary minima by mean local persistence across scales.
    total = dict(life)
    for s in (.6,1.5):
        other = lifetimes(ratio(s))
        for i in life:
            total[i] += max((v for j,v in other.items() if
                             abs(i//N-j//N)<=1 and abs(i%N-j%N)<=1),default=0)
    low = [ratio(1,t)<.75 for t in (0,1)]+[field<.75]
    _,past = spans(low[0],low[1])
    _,recent = spans(low[1],low[2])
    _,chain = spans(past & low[1],low[2])
    temporal = {i:life[i]*(1+int(recent.flat[i])+int(chain.flat[i])) for i in life}
    scores = []
    for r in (1,2,3):
        kernel = (distance(112)<=r*r)[7-r:8+r,7-r:8+r].astype(float)
        n,m = [convolve(v.astype(float),kernel,mode='constant') for v in (y[-1],e[-1])]
        scores.append(np.where(n<m,m-n+n*np.log(np.maximum(n,1)/m),0))
    scan = np.maximum.reduce(scores)
    j = int(scan.argmax())
    # Gamma(shape=4, rate=4) prior on the Poisson rate multiplier.
    posterior = gammainc(4+y[-1],.75*(4+e[-1]))
    picks = [rng.choice(N*N,2,replace=False),np.argsort(y[-1].ravel()/e[-1].ravel(),kind='stable')[:2],
             [a,far],[j,np.where(distance(j)>=16,scan,-1).argmax()],
             [a,depth],[a,choose(life)],[a,choose(ext)],[a,choose(total)],[a,choose(temporal)],
             np.argsort(-posterior.ravel(),kind='stable')[:2]]
    return np.array(picks),float(scan.max()),len(life)
