from pathlib import Path
from multiprocessing import Pool
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.special import gammainc
from .generator import simulate,FAMILIES
from .model import regional,linkage,fusion,average
from research.calibration import scan
from voidbench_v02.methods import lifetimes

ROOT=Path(__file__).parent
NAMES='joint audit raw smooth poisson spatial variance gamma persistence bayes_count audit_min audit_pool'.split()


def tile(a):
    return a.reshape(5,3,5,3).sum(axis=(1,3)).ravel()


def inputs(f,i,split):
    y,e,m,rng,q,mu=simulate(f,i,split)
    mask=m[rng.integers(2)].reshape(15,15)
    # Each of four verified events per tile independently samples a cell.
    capture=.95*(1-(1-q)*tile(mask)/9.)
    u=rng.random((4,25))
    case=u<capture
    clean=u<.95
    shift=u<.90
    return y,e,case,clean,shift


def counts(y,e):
    x=y[-1].astype(float)
    m=e[-1]
    r=x/m
    z=gaussian_filter(x,1)/gaussian_filter(m,1)
    # Local expected reports rescaled by a broader smoothed neighbourhood ratio.
    scale=gaussian_filter(x,2.5)/gaussian_filter(m,2.5)
    local=np.maximum(m*scale,1.e-8)
    v=(m-x)/np.sqrt(m+.15*m*m)
    return [-r.min(),-z.min(),scan(y,e),scan(y,local[None]),v.max(),
            gammainc(4+x,.75*(4+m)).max(),max(lifetimes(z).values(),default=0.)]


def batch(job):
    f,start,stop,split=job
    a=[inputs(f,i,split) for i in range(start,stop)]
    y=np.array([tile(r[0][-1]) for r in a])
    e=np.array([tile(r[1][-1]) for r in a])
    other=np.array([counts(r[0],r[1]) for r in a])
    c=regional(y,e)
    result=[]
    for j in (2,3,4):
        h=np.array([r[j] for r in a])
        h4=h.sum(1)
        l=linkage(h4,4)
        h1=linkage(h[:,0],1)
        result.append(np.column_stack([fusion(c,l),average(l),other,average(c),
                                      -h4.min(1),-h4.sum(1),fusion(c,h1),average(h1)]))
    return np.stack(result,axis=1)


def run():
    with Pool(6) as pool:
        for split in [330,331]:
            for f in FAMILIES:
                size=(500 if split==330 else 5000) if f in FAMILIES[:8] else (4000 if split==330 else 10000)
                jobs=[(f,i,min(i+100,size),split) for i in range(0,size,100)]
                out=np.concatenate(pool.map(batch,jobs))
                assert np.isfinite(out).all()
                np.save(ROOT/f'{split}_{f}.npy',out)
                print(split,f,len(out),flush=True)


if __name__=='__main__':
    run()
