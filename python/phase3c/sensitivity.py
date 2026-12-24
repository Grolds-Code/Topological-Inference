from .run import inputs,tile,FAMILIES
from .model import regional,linkage,fusion
from .analyze import thresholds,data
import numpy as np


def run():
    t=thresholds(data(330)[1])[0]
    a=[inputs(f,i,331) for f in FAMILIES for i in range(50)]
    y=np.array([tile(r[0][-1]) for r in a])
    e=np.array([tile(r[1][-1]) for r in a])
    h=np.array([r[2].sum(0) for r in a])
    l=linkage(h,4)
    scores=[fusion(regional(y,e,n),l) for n in (7,15,31,61)]
    for n,s in zip((7,15,31),scores):
        diff=abs(s-scores[-1])
        print(n,'vs 61, median p95 max absolute log score delta',*np.quantile(diff,[.5,.95,1]),
              'fixed threshold flips',int(((s>t)!=(scores[-1]>t)).sum()))


if __name__=='__main__':
    run()
