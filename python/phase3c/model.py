"""Count and linkage likelihoods. Map batches in rows, 25 tiles in columns."""
from functools import lru_cache
import numpy as np
from scipy.special import logsumexp


def patches():
    cells=np.arange(25).reshape(5,5)
    blocks=[np.isin(cells,cells[i:i+2,j:j+2]).ravel() for i in range(4) for j in range(4)]
    return np.vstack([np.eye(25),blocks])


P=patches()
Q=np.array([.40,.65,.85])
K=16.


@lru_cache(None)
def nodes(n,sd):
    x,w=np.polynomial.hermite.hermgauss(n)
    return np.exp(np.sqrt(2)*sd*x-sd**2/2),np.log(w/np.sqrt(np.pi))


def regional(y,e,order=7):
    """Log marginal count likelihood ratios for every q and patch."""
    y,e=np.asarray(y,float),np.asarray(e,float)
    if y.shape!=e.shape or y.ndim!=2 or y.shape[1]!=25 or not np.all(
            np.isfinite(y)&np.isfinite(e)&(e>0)&(y>=0)&(y==np.floor(y))):
        raise ValueError('invalid counts or exposure')
    g,lw=nodes(order,.18)
    u,lu=nodes(order,.16)
    # Gamma-Poisson integrated likelihood. Constants depending only on y cancel.
    def local(scale):
        v=e[:,:,None]*scale*u
        return logsumexp(y[:,:,None]*np.log(v)-(K+y[:,:,None])*np.log(K+v)+lu,axis=2)
    parts=[]
    for scale,w in zip(g,lw):
        b=local(scale)
        null=b.sum(1)+w
        differences=np.stack([(local(scale*q)-b)@P.T for q in Q],axis=1)
        parts.append((null,differences))
    logw=np.stack([a for a,_ in parts])
    logw-=logsumexp(logw,axis=0)
    return logsumexp(np.stack([b for _,b in parts])+logw[:,:,None,None],axis=0)


def linkage(h,n,p=.95):
    h=np.asarray(h,float)
    if h.ndim!=2 or h.shape[1]!=25 or not np.all((h>=0)&(h<=n)&(h==np.floor(h))) or not 0<p<1:
        raise ValueError('invalid verification data')
    return np.stack([(h*np.log(q)+(n-h)*np.log((1-p*q)/(1-p)))@P.T for q in Q],axis=1)


def average(x):
    return logsumexp(x,axis=(1,2))-np.log(len(Q)*len(P))


def fusion(count,audit):
    c=average(count)
    return average(count+audit)-np.logaddexp(0,c)+np.log(2)
