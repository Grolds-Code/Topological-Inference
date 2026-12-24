"""Map-level tolerance limits and exploratory power replay."""
import numpy as np
from scipy.stats import binom
from voidbench_v02.study import simulate, FAMILIES
from voidbench_v02.analysis import read
from voidbench_v02.methods import distance
from scipy.ndimage import convolve


def rank(n, alpha, delta):
    """One-based rank. n+1 denotes an infinite threshold."""
    if not (n>=1 and 0<alpha<1 and 0<delta<1):
        raise ValueError('invalid design')
    lo,hi = 1,n+1
    while lo<hi:
        k = (lo+hi)//2
        if binom.sf(k-1,n,1-alpha)<=delta:
            hi = k
        else:
            lo = k+1
    return lo


def limit(scores, alpha=.05, delta=.05):
    x = np.asarray(scores,float)
    if x.ndim!=2 or min(x.shape)<1 or not np.isfinite(x).all():
        raise ValueError('finite group by sample matrix required')
    k = rank(x.shape[1],alpha,delta/len(x))
    if k>x.shape[1]:
        return k,np.full(len(x),np.inf)
    return k,np.sort(x,axis=1)[:,k-1]


def scan(y,e):
    out = 0.
    for r in (1,2,3):
        disk = (distance(112)<=r*r)[7-r:8+r,7-r:8+r].astype(float)
        n,m = [convolve(v.astype(float),disk,mode='constant') for v in (y[-1],e[-1])]
        out = max(out,float(np.where(n<m,m-n+n*np.log(np.maximum(n,1)/m),0).max()))
    return round(out,8)


def run():
    # New split 310. The two null families were chosen after reviewing v0.2.
    groups = np.array([[scan(*simulate(f,i,310)[:2]) for i in range(2000)]
                       for f in FAMILIES[-2:]])
    cal,test = read()
    k,limits = limit(groups)
    old = np.quantile(cal,.95,method='higher')
    print('rank',k,'limits',*limits,'original',old)
    for label,t in [('original',old),('both',max(limits))]:
        alerts = test[:,:,0]>t
        print(label,'threshold',t)
        for f,a in zip(FAMILIES,alerts):
            print(f,int(a.sum()),'of',len(a))
        print('affected alert fraction',alerts[:8].mean())
    print('v0.2 finite-sample event separation',round(
        (test[-1,:,0]>old).mean()-(test[-2,:,0]>old).mean(),5))


if __name__=='__main__':
    run()
