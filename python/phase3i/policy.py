"""Scout estimators and fresh-sample confirmation rules."""
from functools import lru_cache
import numpy as np
from scipy.special import expit, logit, xlogy
from scipy.linalg import solve
from phase3f.verify import cutoffs

T = .30
CAP = 1960


@lru_cache(None)
def precision(n):
    xy = np.indices((n,n)).reshape(2,-1)
    dist = ((xy[:,:,None]-xy[:,None,:])**2).sum(0)
    return np.linalg.inv(2*np.exp(-dist/2)+.5*np.eye(n*n))


def spatial(x,m,n):
    """Binomial GP posterior mode via damped Newton iteration."""
    Q = precision(n)
    mu = logit(T)
    f = np.full(n*n,mu)
    def loss(z):
        return m@np.logaddexp(0,z)-x@z+.5*(z-mu)@Q@(z-mu)
    for _ in range(40):
        p = expit(f)
        grad = Q@(f-mu)+m*p-x
        if abs(grad).max()<1e-6:
            return p.reshape(n,n)
        step = solve(Q+np.diag(m*p*(1-p)),grad,assume_a='pos')
        value = loss(f)
        for _ in range(30):
            if loss(f-step)<=value+1e-11:
                break
            step *= .5
        f -= step
    raise ArithmeticError('GP mode did not converge')


def allocate(est,budget):
    d = xlogy(est,est/T)+xlogy(1-est,(1-est)/(1-T))
    w = 1/np.clip(d,.04,.25)
    return 1+np.floor((budget-len(w))*w/w.sum()).astype(int)


def fixed(claim,counts,sizes):
    ok = []
    for high,x,n in zip(claim.high,counts,sizes):
        l,h = cutoffs(int(n))
        ok.append(x>=h if high else x<=l)
    return int(claim.enclosed) if all(ok) else -1


@lru_cache(None)
def thresholds(high):
    """First passing count (high) or last passing count (low), indexed by units."""
    n = np.arange(1,CAP+1)
    rates = (.45,.60) if high else (.10,.20)
    # log wealth is affine in count for binary observations only.
    def passes(x):
        l,r = [x*np.log(q/T)+(n-x)*np.log((1-q)/(1-T)) for q in rates]
        return np.logaddexp(l,r)>=np.log(40.)
    left,right = np.zeros_like(n),n+1
    for _ in range(CAP.bit_length()):
        mid = (left+right)//2
        move = passes(mid)==high
        right = np.where(move,mid,right)
        left = np.where(move | (left==right),left,mid+1)
    return left if high else left-1


def block_wealth(means,high):
    rates = (.45,.60) if high else (.10,.20)
    l,r = [np.log1p((q-T)*(means-T)/(T*(1-T))).cumsum() for q in rates]
    return np.logaddexp(l,r)-np.log(2.)


def sequential(claim,events,lookup,budget,block=1):
    """Evaluate prefixes only. Later simulated outcomes never affect stopping."""
    if block not in (1,10) or not 0<=budget<=CAP or events.shape[1]<budget:
        raise ValueError('invalid schedule')
    used = 0
    for site,high in zip(claim.sites,claim.high):
        left = ((budget-used)//block)*block
        row = events[lookup[site],:left]
        if block==1:
            x = row.cumsum()
            cut = thresholds(high)[:left]
            passed = x>=cut if high else x<=cut
        else:
            passed = block_wealth(row.reshape(-1,block).mean(1),high)>=np.log(20.)
        if not passed.any():
            return -1,used+left
        used += (int(passed.argmax())+1)*block
    return int(claim.enclosed),used
