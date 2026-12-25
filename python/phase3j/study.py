from pathlib import Path
import numpy as np
from scipy.special import expit,logit
from phase3h.study import field_for,scout,propose,enclosed,upper
from phase3i.policy import sequential
from .calibration import bounds,classify,calibrate

ROOT = Path(__file__).parent
CASES = ('primary','replicate','gradient','step','flat','sparse','shared')
BUDGET = (200,500,1000,1960)
NAMES = ('centre','selected','five','nine')
LOG7 = np.log(7.)


def maps(case,count):
    g,r,s,v = map(np.random.default_rng,np.random.SeedSequence(1058101+CASES.index(case)).spawn(4))
    p = np.stack([field_for(g,'primary') for _ in range(count)])
    b = g.uniform(0,LOG7,(count,1,1))
    L = 0.
    if case=='gradient':
        i,j = np.indices((9,9))
        z = np.where(g.integers(2,size=b.shape),i,j)
        b = .2*np.where(g.integers(2,size=b.shape),z,8-z)
        L = .2
    if case=='step':
        b = np.zeros_like(p)
        b[:,1:-1,1:-1] = L = LOG7
    if case=='flat':
        p = np.where(p>.3,.50,.125)
        b = np.where(p>.3,LOG7,0.)
        L = LOG7
    q = expit(logit(p)-b)
    n = 200 if case=='sparse' else 2000
    x = r.binomial(n,q).reshape(count,81)
    return p,q,x,n,L,s,v


def policies(x):
    def repeat(values):
        return np.tile(values,(len(x),1))
    return (repeat([40]),abs(x).argmin(axis=1)[:,None],repeat([40,20,24,56,60]),
            repeat([i*9+j for i in (1,4,7) for j in (1,4,7)]))


def simulate(case,count):
    p,q,x,n,L,s,v = maps(case,count)
    truth = enclosed(p>.3).astype(int)
    rates = (q if case=='shared' else p).reshape(count,81)
    anchors = policies(x-.25*n)
    audit = np.empty((count,4,2),int)
    counts = [np.empty((count,4,a.shape[1]),int) for a in anchors]
    for i,rate in enumerate(rates):
        prefix = (s.random((81,50))<rate[:,None]).cumsum(1)
        plans = []
        sites = set(np.concatenate([a[i] for a in anchors]))
        for B in BUDGET:
            f,u = scout(prefix,5*((810*B)//(1960*5)))
            c = propose(f>.30)
            sites.update(c.sites)
            plans.append((c,u))
        sites = sorted(sites)
        lookup = {j:k for k,j in enumerate(sites)}
        events = v.random((len(sites),1960))<rate[sites,None]
        for h,(a,store) in enumerate(zip(anchors,counts)):
            ids = a[i]
            for j,B in enumerate(BUDGET):
                m = B//len(ids)
                store[i,j] = prefix[ids,min(50,m)-1]
                if m>50:
                    store[i,j] += events[[lookup[k] for k in ids],:m-50].sum(1)
        for j,(B,(c,u)) in enumerate(zip(BUDGET,plans)):
            d,cost = sequential(c,events,lookup,B-u)
            audit[i,j] = d,cost+u
    qb = bounds(x,n)
    raw = enclosed(x.reshape(-1,9,9)>n*.30).astype(int)
    free = classify(qb[0],expit(logit(qb[1])+LOG7))
    # Each arm stores decision, external cost and incompatible bounds flag.
    data = np.zeros((count,4,1+3*(3+4*(1+int(L>0)))),dtype=np.int16)
    data[:,:,0] = truth[:,None]
    data[:,:,1] = raw[:,None]
    data[:,:,4] = free[:,None]
    data[:,:,7:9] = audit
    for j,B in enumerate(BUDGET):
        col = 10
        for drift in ([0.,L] if L else [0.]):
            for a,store in zip(anchors,counts):
                m = B//a.shape[1]
                d,conflict = calibrate(qb,a,bounds(store[:,j],m),drift)
                data[:,j,col] = d
                data[:,j,col+1] = m*a.shape[1]
                data[:,j,col+2] = conflict
                col += 3
    return data


def report(case,data):
    y = data[:,0,0]
    print(case,len(y),'enclosed',y.sum())
    print('budget method TP TN wrong abstain wrong/answered mean_external conflicts')
    names = ('raw','bounded','audit')+NAMES+tuple('drift_'+k for k in NAMES)
    for j,B in enumerate(BUDGET):
        a = data[:,j]
        for k,name in enumerate(names[:(a.shape[1]-1)//3]):
            d,cost,bad = a[:,1+3*k:4+3*k].T
            assert (cost<=B).all()
            w = ((d>=0)&(d!=y)).sum()
            print(B,name,((d==1)&(y==1)).sum(),((d==0)&(y==0)).sum(),w,(d<0).sum(),
                  round(w/(d>=0).sum(),5) if (d>=0).any() else 'NA',round(cost.mean(),2),bad.sum())
    if case in CASES[:2]:
        a = data[:,1]
        d = a[:,13]
        diff = (d==y).astype(float)-(a[:,7]==y)
        h = 1.96*diff.std(ddof=1)/np.sqrt(len(y))
        u = upper(((d>=0)&(d!=y)).sum(),len(y))
        print('wins losses gain lower upper pp wrong_upper pass',(diff>0).sum(),(diff<0).sum(),
              *np.round(100*np.array([diff.mean(),diff.mean()-h,diff.mean()+h]),5),u,
              bool(diff.mean()>h and u<.05))


if __name__=='__main__':
    records = {}
    for case in CASES:
        records[case] = simulate(case,3000 if case in CASES[:2] else 1000)
        report(case,records[case])
    np.savez_compressed(ROOT/'records.npz',**records)
