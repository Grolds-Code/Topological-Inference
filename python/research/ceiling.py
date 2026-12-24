"""Fresh-split upper bound for deterministic fixed thresholds on one frozen scan."""
from math import sqrt,log
from scipy.stats import binom
import numpy as np
from .calibration import scan,simulate,FAMILIES


def lower_rank(n,alpha=.05,delta=.025):
    # Largest k with P(Bin(n,1-alpha) < k) <= delta.
    return int(binom.ppf(delta,n,1-alpha))


def bound(x,affected,alpha=.05,delta=.05):
    k = lower_rank(len(x),alpha,delta/2)
    lower = np.sort(x)[k-1] if k else -np.inf
    p = np.mean(affected>lower)
    return k,lower,p,min(1.,p+sqrt(log(2/delta)/(2*affected.size)))


def run():
    null = np.array([scan(*simulate('clean_correlated',i,311)[:2]) for i in range(3000)])
    affected = np.array([[scan(*simulate(f,i,312)[:2]) for i in range(1000)]
                         for f in FAMILIES[:8]])
    k,t,p,u = bound(null,affected)
    print('lower rank',k,'threshold floor',t,'observed affected fraction',p,'upper limit',u)
    print('counts by affected family',*(affected>t).sum(axis=1))


if __name__=='__main__':
    run()
