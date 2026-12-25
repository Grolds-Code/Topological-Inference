"""Run as python -m phase3f.study from python/. No real records."""
from pathlib import Path
import numpy as np
from scipy.stats import beta
from phase3d.study import SHAPE
from phase3d.bounds import enclosed,limits,decide,audit_rate
from .verify import propose,verify,monitor

ROOT=Path(__file__).parent
SEED=331706
LABELS=['discovery','uniform','selected','bonferroni','robust']
SCENARIOS=['primary','equal','hidden','shared','near','contaminated']


def batch(name,index,size=500):
    streams=np.random.SeedSequence([SEED,SCENARIOS.index(name),index]).spawn(5)
    g,first,wide,fresh,sentinel=map(np.random.default_rng,streams)
    shape=g.integers(5,size=size)
    high=SHAPE[shape]
    regime=g.integers(3,size=size) if name=='primary' else np.full(size,2 if name in ('hidden','shared') else 0)
    p=np.where(high,.32,.28) if name in ('near','contaminated') else np.where(high,.5,.125)
    r=np.where(regime[:,None,None]==1,.5,np.where((regime[:,None,None]==2)&high,1/7,1.))
    q=audit_rate(p,r)
    v=q if name=='shared' else p
    if name=='contaminated':
        v=.95*p+.05*(~high)
    discovery=first.binomial(200,q)>60
    uniform=decide(*limits(wide.binomial(40,v),40,1.,1.))
    alarm=monitor(sentinel.binomial(200,q),sentinel.binomial(200,v),200)
    truth=enclosed(high)
    result=[]
    for i,grid in enumerate(discovery):
        claim=propose(grid)
        k=len(claim.sites)
        n=1960//k
        counts=fresh.binomial(n,v[i].ravel()[list(claim.sites)])
        result.append([shape[i],regime[i],truth[i],alarm[i],k,n*k,claim.enclosed,uniform[i],
                       verify(claim,counts,n),verify(claim,counts,n,.05/k),
                       verify(claim,counts,n,eps=.05)])
    return np.asarray(result,dtype=np.int16)


def summarize(x):
    y=x[:,2]
    print('maps',len(x),'true enclosures',y.sum(),'warnings',x[:,3].sum(),'mean sites',x[:,4].mean(),
          'mean checks',x[:,5].mean())
    print('method correct wrong abstain wrong_among_answers% true_positive true_negative')
    for name,d in zip(LABELS,x[:,6:].T):
        wrong=((d>=0)&(d!=y)).sum()
        a=(d>=0).sum()
        print(name,a-wrong,wrong,len(x)-a,round(100*wrong/a,5) if a else 'NA',
              ((d==1)&(y==1)).sum(),((d==0)&(y==0)).sum())


def report(x):
    y=x[:,2]
    d=x[:,8]
    diff=(d==y).astype(float)-(x[:,7]==y)
    margin=1.96*diff.std(ddof=1)/np.sqrt(len(x))
    w=((d>=0)&(d!=y)).sum()
    u=beta.ppf(.95,w+1,len(x)-w) if w<len(x) else 1.
    print('gain pp, lower, upper',*np.round(100*np.array([diff.mean(),diff.mean()-margin,diff.mean()+margin]),6))
    print('wrong/map one-sided upper',u,'pass',bool(u<.05 and diff.mean()-margin>.1))
    for j in range(3):
        print('primary regime',j)
        summarize(x[x[:,1]==j])


def run():
    for name in SCENARIOS:
        x=np.vstack([batch(name,i) for i in range(40 if name=='primary' else 10)])
        print(name)
        summarize(x)
        if name=='primary':
            report(x)
        # k and decision data only. Checks are determined by k.
        np.delete(x,5,axis=1).astype('i1').tofile(ROOT/(name+'.bin'))


if __name__=='__main__':
    run()
