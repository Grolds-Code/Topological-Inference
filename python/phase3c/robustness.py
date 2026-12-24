"""Exploratory calibration resampling and leave-one-family-out check."""
import numpy as np
from .analyze import data,thresholds,rank
from .run import FAMILIES


def run():
    cal=data(330)[1]
    t=thresholds(cal)[:2]
    case,groups,_=data(331)
    rng=np.random.default_rng(953)
    a=np.stack([v[:,:2] for v in cal])
    k=rank(4000,.05,.05/6)-1
    print('primary rank',k+1,'cutoffs',*t)
    diffs=[]
    for _ in range(1000):
        idx=rng.integers(0,4000,(3,4000))
        idx[2]=rng.integers(0,500,4000)+np.repeat(np.arange(8)*500,500)
        boot=a[np.arange(3)[:,None],idx]
        cut=np.partition(boot,k,axis=1)[:,k].max(0)
        hit=(case[:,:2]>cut).mean(0)
        diffs.append(hit[0]-hit[1])
    print('Calibration bootstrap pp (2.5%, median, 97.5%)',*np.quantile(np.array(diffs)*100,[.025,.5,.975]))
    print('Fraction >1pp',np.mean(np.array(diffs)>.01))
    print('Subset exclusions, paired difference pp')
    scores=(case[:,:2]>t).reshape(8,-1,2).mean(1)
    for i,f in enumerate(FAMILIES[:8]):
        x=np.delete(scores,i,0).mean(0)
        print('without',f,round(100*(x[0]-x[1]),4))


if __name__=='__main__':
    run()
