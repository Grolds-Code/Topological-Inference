"""Predeclared contrast plus secondary diagnostics. Condition on frozen cutoffs."""
import numpy as np
from scipy.stats import rankdata
from .run import ROOT,FAMILIES,NAMES
from research.calibration import rank
from voidbench_v02.analysis import contrast


def data(split):
    a=[np.load(ROOT/f'{split}_{f}.npy') for f in FAMILIES]
    pairs=np.concatenate(a[:8])
    ordinary,stress=a[-2:]
    assert np.array_equal(pairs[:,0,2:10],pairs[:,1,2:10])
    return pairs[:,0], [ordinary[:,1],stress[:,1],pairs[:,1]], [ordinary[:,2],stress[:,2],pairs[:,2]]


def thresholds(groups):
    z=np.sort(np.stack(groups),axis=1)
    assert z.shape==(3,4000,14)
    indices=[rank(4000,.05,.05/(3*(2 if j<2 else 12)))-1 for j in range(14)]
    assert min(indices)>=3800
    return z[:,indices,np.arange(14)].max(0)


def auc(a,b):
    n,m=len(a),len(b)
    return (rankdata(np.r_[a,b])[:n].sum()-n*(n+1)/2)/(n*m)


def run():
    t=thresholds(data(330)[1])
    a,g,shift=data(331)
    assert a.shape==(40000,14) and [len(x) for x in g]==[10000,10000,40000]
    hits=(a>t).astype(int)
    print('method cutoff affected_hits ordinary_FP stress_FP mimic_FP AUC shifted_ordinary_FP shifted_stress_FP shifted_mimic_FP')
    for j,name in enumerate(NAMES+['joint25','audit25']):
        print(name,round(t[j],9),hits[:,j].sum(),*[(x[:,j]>t[j]).sum() for x in g],
              round(auc(a[:,j],g[-1][:,j]),6),*[(x[:,j]>t[j]).sum() for x in shift])
    d=(hits[:,0]-hits[:,1]).reshape(8,-1)
    print('primary pp and interval',*np.round(100*contrast(d),5))
    print('only joint, only audit, both',int((d>0).sum()),int((d<0).sum()),int((hits[:,0]*hits[:,1]).sum()))
    print('family joint audit mimic_joint mimic_audit')
    for i,f in enumerate(FAMILIES[:8]):
        r=slice(5000*i,5000*(i+1))
        print(f,*hits[r,:2].sum(0),*(g[-1][r,:2]>t[:2]).sum(0))
    # Rows are affected by family, then ordinary, stressed, then paired mimics.
    packed=np.packbits(np.vstack([a,*g,*shift])>t,axis=1,bitorder='little')
    packed.tofile(ROOT/'decisions.bin')


if __name__=='__main__':
    run()
