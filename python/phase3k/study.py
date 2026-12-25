from pathlib import Path
import numpy as np
from scipy.special import logit,expit
from phase3g.study import generate,upper
from phase3d.bounds import enclosed
from .placement import plan,farthest
from .verify import verify

ROOT = Path(__file__).parent
CASES = ('primary','replicate','large','step','irregular','shared','wide','pairs')
ARMS = ('frontier','minimum','adaptive','random','spread')


def split(x):
    """Phase 3J two-means split generalized to square grids."""
    n = int(np.sqrt(x.shape[1]))
    values = logit((x+.5)/2001)
    s = np.sort(values,axis=1)
    left = s.cumsum(axis=1)[:,:-1]
    k = np.arange(1,s.shape[1])
    # Maximise explained sum of squares over all distinct ordered cuts.
    score = left**2/k+(s.sum(1)[:,None]-left)**2/(s.shape[1]-k)
    score[np.diff(s,axis=1)==0] = -np.inf
    best = score.argmax(axis=1)
    cut = s[np.arange(len(x)),best]
    return (values>cut[:,None]).reshape(-1,n,n)


def fields(g,n,case):
    high,_ = generate(g,n)
    p = np.where(high.reshape(n,n),g.uniform(.46,.68,(n,n)),g.uniform(.06,.19,(n,n)))
    if case=='step':
        b = np.zeros_like(p)
        b[1:-1,1:-1] = np.log(7.)
    elif case=='irregular':
        b = g.uniform(0,np.log(7.),p.shape)
    else:
        z = np.indices(p.shape)[g.integers(2)]
        b = 1.6*(z if g.integers(2) else n-1-z)/(n-1)
    return p,expit(logit(p)-b)


def paired(g):
    i,j = abs(np.indices((9,9))-4)
    rim = np.maximum(i,j)==2
    ids = np.flatnonzero(rim&(np.minimum(i,j)<2))
    p = np.where(rim,.50,.125)
    opened = p.copy()
    opened.flat[g.choice(ids)] = .125
    return p,opened


def evaluate(p,q,grid,rand,external,k,shared=False):
    n = len(grid)
    y = int(enclosed((p>.30)[None])[0])
    first = plan(grid,frontier=True)
    best = plan(grid)
    row = [y,int(first.enclosed),len(first.sites),len(best.sites)]
    draws = external.random((grid.size,750))<(q if shared else p).ravel()[:,None]
    for claim,adaptive in ((first,False),(best,False),(best,True)):
        row.extend(verify(grid,claim,draws,k,adaptive))
    for ids in [rand[:k],farthest(n,k)]:
        mask = np.zeros_like(grid)
        mask.flat[list(ids)] = True
        row.extend(verify(grid,plan(grid,mask),draws,k))
    return row


def simulate(case,count):
    g,r,m,v = map(np.random.default_rng,np.random.SeedSequence(1169101+CASES.index(case)).spawn(4))
    n = {'wide':31,'large':13}.get(case,9)
    records = {k:[] for k in ((8,14,20) if case=='primary' else (14,))}
    for _ in range(count):
        if case=='pairs':
            worlds = paired(g)
            q = worlds[0]
        else:
            p,q = fields(g,n,case)
            worlds = (p,)
        x = r.binomial(2000,q).reshape(1,-1)
        grid = split(x)[0]
        rand = m.permutation(n*n)
        for p in worlds:
            seed = v.integers(2**62)
            for k,out in records.items():
                out.append(evaluate(p,q,grid,rand,np.random.default_rng(seed),k,case=='shared'))
    return {case+str(k):np.array(a,dtype=np.int16) for k,a in records.items()}


def report(key,a):
    y = a[:,0]
    print(key,len(y),'enclosed',y.sum(),'raw errors',(a[:,1]!=y).sum())
    print('policy TP TN wrong abstain wrong/answered visits events feasible both_if_pairs')
    for name,i in zip(ARMS,range(4,29,5)):
        d,k,b,f,t = a[:,i:i+5].T
        w = ((d>=0)&(d!=y)).sum()
        both = (d==y).reshape(-1,2).all(1).sum() if key=='pairs14' else '-'
        print(name,((d==1)&(y==1)).sum(),((d==0)&(y==0)).sum(),w,(d<0).sum(),
              round(w/(d>=0).sum(),5) if (d>=0).any() else 'NA',
              round(k.mean(),3),round(b.mean(),2),f.sum(),both)
    if key in ('primary14','replicate14'):
        d = a[:,9]
        delta = (d[y==1]==1).astype(float)-(a[y==1,4]==1)
        mean = delta.mean()
        h = 1.96*delta.std(ddof=1)/np.sqrt(len(delta))
        u = upper(((d>=0)&(d!=y)).sum(),len(y))
        print('gain lower upper pp wrong_upper pass',*np.round(100*np.array([mean,mean-h,mean+h]),4),
              u,bool(mean>h and u<.05))


if __name__=='__main__':
    records = {}
    for case in CASES:
        for key,a in simulate(case,2000 if case in CASES[:2] else 500).items():
            records[key] = a
            report(key,a)
    np.savez_compressed(ROOT/'records.npz',**records)
