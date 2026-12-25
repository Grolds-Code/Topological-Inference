from pathlib import Path
import numpy as np
from scipy.special import expit,logit
from phase3k.study import fields,split,enclosed,upper,verify
from .search import locate,pool

ROOT = Path(__file__).parent
CASES = ('primary','replication','irregular','shared','limited','remote')
ARMS = {'full':(31,), 'nested':(9,17,31), 'intermediate':(17,31)}


def generate(g,case):
    if case!='remote':
        return fields(g,31,case)
    i,j = np.indices((31,31))
    ring = np.maximum(abs(i-15),abs(j-15))==6
    if g.integers(2):
        gate = [(9,15),(21,15),(15,9),(15,21)][g.integers(4)]
        ring[gate] = False
    p = np.where(ring,g.uniform(.46,.68,ring.shape),g.uniform(.06,.19,ring.shape))
    z = (i,j)[g.integers(2)]
    return p,expit(logit(p)-1.6*(z if g.integers(2) else 30-z)/30)


def trial(case,g,r,v):
    p,q = generate(g,case)
    x = r.binomial(2000,q)
    cap = 14 if case=='limited' else 24
    truth = enclosed((p>.30)[None])[0]
    coarse = enclosed(split(pool(x).reshape(1,-1)))[0]
    row = [truth,coarse]
    def read(w):
        start = (31-w)//2
        return x[start:start+w,start:start+w]
    plans = [locate(read,31,scales,cap) for scales in ARMS.values()]
    # Common potential outcomes for sites appearing in any plan.
    rates = (q if case=='shared' else p).ravel()
    ids = sorted(set().union(*(c.sites for c,w in plans)))
    draws = {i:v.random(750)<rates[i] for i in ids}
    for c,w in plans:
        # Fixed verification only consults the shape of this array (no replanning).
        d,k,cost,feasible,_ = verify(np.zeros((31,31),bool),c,draws,cap)
        row.extend([d,w,k,cost,feasible,int(c.enclosed),len(c.sites)])
    return row


def simulate(case,n):
    streams = tuple(map(np.random.default_rng,np.random.SeedSequence(1270101+CASES.index(case)).spawn(3)))
    return np.array([trial(case,*streams) for _ in range(n)],dtype=np.int16)


def report(case,a):
    y = a[:,0]
    print(case,len(y),'enclosed',y.sum(),'coarse errors',(a[:,1]!=y).sum())
    print('arm TP TN wrong abstain wrong/answers sites_read visits draws stopped_9/17/31')
    for j,name in enumerate(ARMS):
        d,w,k,cost = a[:,2+7*j:6+7*j].T
        wrong = ((d>=0)&(d!=y)).sum()
        print(name,((d==1)&(y==1)).sum(),((d==0)&(y==0)).sum(),wrong,(d<0).sum(),
              round(wrong/(d>=0).sum(),5) if (d>=0).any() else 'NA',
              round((w*w).mean(),3),round(k.mean(),3),round(cost.mean(),3),
              *[(w==s).sum() for s in [9,17,31]])
    d = a[:,9]
    delta = (d==y).astype(float)-(a[:,2]==y)
    m = delta.mean()
    h = 1.96*delta.std(ddof=1)/np.sqrt(len(a))
    fraction = np.mean(a[:,10]**2)/961
    u = upper(((d>=0)&(d!=y)).sum(),len(a))
    print('wins losses gain lower upper pp read_fraction wrong_upper',
          (delta>0).sum(),(delta<0).sum(),*np.round([100*m,100*(m-h),100*(m+h),fraction,u],6))
    if case in CASES[:2]:
        print('pass',bool(m-h>-.03 and fraction<=.8 and u<.05))


if __name__=='__main__':
    data = {}
    for case in CASES:
        data[case] = simulate(case,1000 if case in CASES[:2] else 300)
        report(case,data[case])
    np.savez_compressed(ROOT/'records.npz',**data)
