"""Independent boundary recursion and information comparison."""
import numpy as np
from phase3h.information import bound
from .study import ROOT,field_for,enclosed
from .policy import T,CAP,thresholds


def crossing(high,n=CAP):
    # Keep only probability mass that has not yet crossed.
    alive = np.ones(1)
    hit = 0.
    for cut in thresholds(high)[:n]:
        mass = np.zeros(len(alive)+1)
        mass[1:] += T*alive
        mass[:-1] += (1-T)*alive
        mask = np.arange(len(mass))>=cut if high else np.arange(len(mass))<=cut
        hit += mass[mask].sum()
        mass[mask] = 0
        alive = mass
    return hit


def audit(a):
    g = np.random.default_rng(np.random.SeedSequence(947101).spawn(3)[0])
    values = []
    for i,row in enumerate(a):
        p = field_for(g,'primary')
        assert enclosed((p>T)[None])[0]==row[0]
        if row[0]:
            values.append((i,sum(bound(p)),row[6],row[5]))
        if len(values)==50:
            break
    return np.array(values)


if __name__=='__main__':
    for high in (False,True):
        print('high',high,'boundary crossing',crossing(high))
    with np.load(ROOT/'records.npz') as records:
        a = audit(records['primary'])
    print('mean bound, mean realized cost, ratio of means, recovered',
          a[:,1].mean(),a[:,2].mean(),a[:,2].sum()/a[:,1].sum(),sum(a[:,3]==1))
    np.savetxt(ROOT/'information.csv',a,delimiter=',',fmt=['%d','%.8f','%d','%d'],
               header='map_index,bound,realized_cost,decision',comments='')
