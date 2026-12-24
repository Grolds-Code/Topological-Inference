"""Run from python/ with python -m phase3d.study."""
import csv
from pathlib import Path
import numpy as np
from scipy.stats import beta
from .bounds import audit_rate,limits,decide,enclosed,CUT

ROOT=Path(__file__).parent
SEED=331704
SHAPES=('low','rim','opening','solid','strip')
REGIMES=('equal','half','quarter','hidden')
I,J=np.indices((7,7))
D=np.maximum(abs(I-3),abs(J-3))
SHAPE=np.stack([D<0,D==2,(D==2)&~((I==1)&(J==3)),D<=2,(D==2)|(J==6)])


def design(shape,regime):
    mask=SHAPE[shape]
    p=np.where(mask,.5,.125)
    rates=np.array([1.,.5,.25,1.])[regime,None,None]
    r=np.where((regime[:,None,None]==3)&mask,1/7,rates)
    return p,r


def metrics(y,d,cover=None):
    answered=d>=0
    wrong=answered&(d!=y)
    return [len(y),answered.sum(),wrong.sum(),(d==1).sum(),
            '' if cover is None else cover.sum()]


def primary():
    g=np.random.default_rng([SEED,0])
    summary=np.zeros(5,int)
    for _ in range(20):
        p,r=design(g.integers(5,size=1000),g.integers(2,size=1000))
        x=g.binomial(200,audit_rate(p,r))
        l,u=limits(x,200)
        summary+=metrics(enclosed(p>CUT),decide(l,u),((l<=p)&(p<=u)).all((1,2)))
    n,a,w,pos,c=summary
    upper=beta.ppf(.95,w+1,n-w) if w<n else 1.
    print('primary maps, answered, wrong, called enclosed, simultaneous coverage',*summary)
    print('wrong/map',w/n,'one-sided upper',upper,'answered/map',a/n)
    print('conditional error',w/a if a else 'undefined','pass',bool(upper<.05 and a/n>=.25))


def factorial():
    with (ROOT/'cells.csv').open('w',newline='') as fp:
        w=csv.writer(fp)
        w.writerow(['n','selection','shape','rule','maps','answered','wrong','positive','covered'])
        for n in (50,200,1000):
            for j,reg in enumerate(REGIMES):
                for k,shape in enumerate(SHAPES):
                    p,r=design(np.full(2000,k),np.full(2000,j))
                    y=enclosed(p>CUT)
                    # Shared random numbers within each size across shape and regime
                    # for the identical visible process. Audits use separate streams.
                    lists=np.random.default_rng([SEED,1,n]).poisson(40,(2000,7,7,7))
                    # Last dimension indexes 001,010,011,100,101,110,111.
                    odds=np.prod(lists[..., [0,1,3,6]]+.5,axis=-1)/np.prod(lists[..., [2,4,5]]+.5,axis=-1)
                    estimate=odds/(odds+(lists+.5).sum(-1))
                    x=np.random.default_rng([SEED,2,n,j,k]).binomial(n,audit_rate(p,r))
                    for name,d in [('loglinear',enclosed(estimate>CUT)),('plugin',enclosed(x/n>CUT))]:
                        w.writerow([n,reg,shape,name,*metrics(y,d)])
                    for name,low,high in [('bounded',.5,1.),('naive',1.,1.),('oracle',r,r),('wide',1/7,1.)]:
                        l,u=limits(x,n,low,high)
                        w.writerow([n,reg,shape,name,*metrics(y,decide(l,u),((l<=p)&(p<=u)).all((1,2)))])


def report():
    with (ROOT/'cells.csv').open() as f:
        rows=list(csv.DictReader(f))
    print('n regime method answered% wrong% abstain% error_given_answer% coverage%')
    for n,reg,rule in dict.fromkeys((x['n'],x['selection'],x['rule']) for x in rows):
        sub=[x for x in rows if (x['n'],x['selection'],x['rule'])==(n,reg,rule)]
        assert len(sub)==5
        a,w,c=[sum(int(x[t] or 0) for x in sub) for t in ('answered','wrong','covered')]
        print(n,reg,rule,a/100,w/100,(10000-a)/100,round(w*100/a,4) if a else 'NA',
              c/100 if sub[0]['covered'] else 'NA')


if __name__=='__main__':
    primary()
    factorial()
    report()
