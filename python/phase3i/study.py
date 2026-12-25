from pathlib import Path
import numpy as np
from phase3h.study import field_for,stream,scout,enclosed,propose,upper
from .policy import CAP,T,allocate,spatial,fixed,sequential

ROOT = Path(__file__).parent
CASES = ('primary','replication','large','smooth','cluster','bias','near')
METHODS = ('base','KL','sequential','uniform','GP')


def trial(case,p,first,last):
    n = len(p)
    truth = int(enclosed((p>T)[None])[0])
    q = p.copy()
    if case=='bias':
        a = q[1:-1,1:-1]
        a[:] = a/(7*(1-a)+a)
    cluster = case=='cluster'
    prefix = stream(first,q.ravel(),50,cluster).cumsum(1)
    f,u = scout(prefix,810)
    c = propose(f>T)
    idx = np.arange(n*n)
    m = 810//len(idx)+(idx<810%len(idx))
    x = prefix[idx,m-1]
    raw = propose((x/m).reshape(n,n)>T)
    gp = propose(spatial(x,m,n)>T)
    sites = sorted(set(c.sites+raw.sites+gp.sites))
    lookup = {s:i for i,s in enumerate(sites)}
    events = stream(last,q.ravel()[sites],CAP-u,cluster)
    row = [truth]
    k = len(c.sites)
    for sizes in [np.full(k,(CAP-u)//k),allocate(f.ravel()[list(c.sites)],CAP-u)]:
        counts = [events[lookup[i],:j].sum() for i,j in zip(c.sites,sizes)]
        row.extend([fixed(c,counts,sizes),u+sizes.sum()])
    for claim,spent in [(c,u),(raw,810),(gp,810)]:
        d,cost = sequential(claim,events,lookup,CAP-spent,10 if cluster else 1)
        row.extend([d,cost+spent])
    row.extend([u,k,int(c.enclosed)])
    return row


def simulate(case,size):
    g,first,last = map(np.random.default_rng,np.random.SeedSequence(947101+CASES.index(case)).spawn(3))
    rows = []
    for _ in range(size):
        p = field_for(g,case)
        if case=='near':
            p = np.where(p>T,.32,.28)
        rows.append(trial(case,p,first,last))
    return np.array(rows,dtype=np.int16)


def comparison(a):
    y,b,s = a[:,0],a[:,1],a[:,5]
    delta = (s==y).astype(float)-(b==y)
    h = 1.96*delta.std(ddof=1)/np.sqrt(len(y))
    print('wins losses gain lower upper pp',(delta>0).sum(),(delta<0).sum(),
          *np.round(100*np.array([delta.mean(),delta.mean()-h,delta.mean()+h]),4))
    return delta.mean()-h


def report(case,a):
    y = a[:,0]
    print(case,len(a),'enclosed',y.sum())
    print('policy TP TN wrong abstain wrong/answered mean_draws')
    for i,name in enumerate(METHODS):
        d,cost = a[:,1+2*i:3+2*i].T
        assert cost.max()<=CAP
        w = ((d>=0)&(d!=y)).sum()
        print(name,((d==1)&(y==1)).sum(),((d==0)&(y==0)).sum(),w,(d<0).sum(),
              round(w/(d>=0).sum(),6) if (d>=0).any() else 'NA',round(cost.mean(),2))
    if case in CASES[:2]:
        lo = comparison(a)
        pos = comparison(a[y==1])
        d = a[:,5]
        u = upper(((d>=0)&(d!=y)).sum(),len(a))
        print('wrong upper',u,'pass',bool(lo>0 and pos>-.02 and u<.05))


if __name__=='__main__':
    data = {}
    for case in CASES:
        a = simulate(case,3000 if case in CASES[:2] else 750)
        report(case,a)
        data[case] = a
    np.savez_compressed(ROOT/'records.npz',**data)
