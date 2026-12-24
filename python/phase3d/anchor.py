"""Exploratory exact design for two specified worlds, independent unbiased checks."""
from scipy.stats import binom


def design(null=.125,alt=.5,alpha=.05,power=.95,locations=1):
    """First feasible fixed sample size with a deterministic binomial upper tail."""
    if not (0<null<alt<1 and 0<alpha<power<1 and locations>=1):
        raise ValueError('invalid design')
    for n in range(1,10001):
        k=int(binom.isf(alpha/locations,n,null))+1
        fp=binom.sf(k-1,n,null)
        tp=binom.sf(k-1,n,alt)
        if fp<=alpha/locations and tp>=power:
            return n,k,fp,tp
    raise ValueError('no solution up to cap')


if __name__=='__main__':
    for a in (1,16,49):
        print('locations',a,'n per site, trigger, null tail, alternative power',*design(locations=a))
