"""Independent archive replay and an exact data-reuse counterexample."""
import numpy as np
from scipy.stats import binom
from .study import ROOT,SCENARIOS,summarize,report
from .verify import cutoffs


def read(name):
    a=np.fromfile(ROOT/(name+'.bin'),dtype='i1').reshape(-1,10).astype(int)
    assert len(a)==(20000 if name=='primary' else 5000)
    return np.insert(a,5,(1960//a[:,4])*a[:,4],axis=1)


def run():
    for name in SCENARIOS:
        a=read(name)
        print(name)
        summarize(a)
        if name=='primary':
            report(a)


def reuse(n=200):
    # Centre known low. Four high neighbours. Testing the lowest observed
    # count using those same data selects among four independent nulls.
    l,_=cutoffs(n)
    tail=binom.cdf(l,n,.3001)
    return l,tail,1-(1-tail)**4


if __name__=='__main__':
    run()
