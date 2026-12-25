"""Locked new-seed confirmation, paired prefixes."""
import numpy as np
from scipy.stats import beta
from .study import ROOT,SHAPE,audit_rate,enclosed
from .verify import propose,verify


def run():
    rows=[]
    for b in range(40):
        g,first,fresh=[np.random.default_rng(s) for s in np.random.SeedSequence([391726,b]).spawn(3)]
        high=SHAPE[g.integers(5,size=500)]
        truth=enclosed(high)
        reg=g.integers(3,size=500)[:,None,None]
        p=np.where(high,.50,.125)
        r=np.where(reg==1,.5,np.where((reg==2)&high,1/7,1.))
        grid=first.binomial(200,audit_rate(p,r))>60
        for i,a in enumerate(grid):
            claim=propose(a)
            k=len(claim.sites)
            n=1960//k
            cap=min(n,160)
            probs=p[i].ravel()[list(claim.sites)]
            counts=fresh.binomial(cap,probs)
            short=verify(claim,counts,cap)
            full=verify(claim,counts+fresh.binomial(n-cap,probs),n)
            rows.append([truth[i],short,full,k])
    x=np.array(rows,dtype='i1')
    x.tofile(ROOT/'replicate.bin')
    y,s,f,k=x.astype(int).T
    lost=((f==y)&(s!=y)).sum()
    wrong=((s>=0)&(s!=y)).sum()
    upper=lambda w: beta.ppf(.95,w+1,len(x)-w) if w<len(x) else 1.
    cost=np.mean(k*np.minimum(1960//k,160))
    baseline=np.mean(k*(1960//k))
    print('correct capped/full, gains, losses, wrong capped',sum(s==y),sum(f==y),sum((s==y)&(f!=y)),lost,wrong)
    print('loss upper, wrong upper',upper(lost),upper(wrong))
    print('draws capped/full, relative reduction',cost,baseline,1-cost/baseline)
    print('pass',bool(upper(lost)<.01 and upper(wrong)<.05 and cost<1000))


if __name__=='__main__':
    run()
