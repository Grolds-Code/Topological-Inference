"""Exploratory verification allocation ablations. Fresh streams, same maps."""
import numpy as np
from .checks import read,reuse
from .study import SEED,SHAPE,audit_rate
from .verify import propose,verify


def run():
    x=read('primary')
    limits=[40,80,160,320,640,980,1960]
    out=np.zeros((len(limits),5),int)
    for b in range(40):
        streams=np.random.SeedSequence([SEED,0,b]).spawn(6)
        g,first=np.random.default_rng(streams[0]),np.random.default_rng(streams[1])
        hold=np.random.default_rng(streams[5])
        shapes=g.integers(5,size=500)
        regimes=g.integers(3,size=500)
        high=SHAPE[shapes]
        p=np.where(high,.50,.125)
        r=np.where(regimes[:,None,None]==1,.5,np.where((regimes[:,None,None]==2)&high,1/7,1.))
        grid=first.binomial(200,audit_rate(p,r))>60
        for j,a in enumerate(grid):
            claim=propose(a)
            row=x[500*b+j]
            k=len(claim.sites)
            assert k==row[4] and claim.enclosed==row[6]
            # cap each site at the specified number, keep total <=1960
            counts=np.zeros(k,int)
            prev=0
            for idx,cap in enumerate(limits):
                n=min(cap,1960//k)
                counts+=hold.binomial(n-prev,p[j].ravel()[list(claim.sites)])
                prev=n
                d=verify(claim,counts,n)
                out[idx]+=[d==row[2],d>=0 and d!=row[2],d==1 and row[2]==1,k*n,d<0]
    print('site cap, correct, wrong, true positives, mean verification draws, abstain')
    for cap,(a,w,tp,c,u) in zip(limits,out):
        print(cap,a,w,tp,c/len(x),u)
    print('reuse: cutoff, fresh error, reused error',*reuse())


if __name__=='__main__':
    run()
