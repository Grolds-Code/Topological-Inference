"""Necessary per-pivotal-site evidence and a constructive uniform upper bound."""
from math import log,ceil
from scipy.stats import binom

def kl(p,q):
    return p*log(p/q)+(1-p)*log((1-p)/(1-q))


def necessary(low,high,success=.90,error=.05):
    if not 0<low<high<1 or not 0<error<success<1:
        raise ValueError('ordered interior probabilities required')
    return kl(success,error)/kl(high,low)


def sufficient(low,high,cells=81,alpha=.05):
    # First sample size for this likelihood rule meeting a union bound.
    slope = log(high/low)
    offset = log((1-low)/(1-high))
    for n in range(1,100000):
        cut = int(n*offset/(slope+offset))+1
        worst = max(binom.sf(cut-1,n,low),binom.cdf(cut-1,n,high))
        if cells*worst<=alpha:
            return n,cut,cells*worst
    raise ValueError('increase search limit')


if __name__=='__main__':
    for rates in [(.125,.50),(.28,.32)]:
        bound = necessary(*rates)
        n,k,risk = sufficient(*rates)
        print(rates,'per pivotal high',bound,'12 gates',ceil(12*bound),
              'uniform n, cutoff, total, risk bound',n,k,81*n,risk)
