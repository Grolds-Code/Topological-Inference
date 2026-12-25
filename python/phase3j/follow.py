"""Routine-data controls and two observationally identical worlds."""
import numpy as np
from scipy.special import logit,expit
from .study import ROOT,LOG7,field_for,enclosed,propose,sequential,bounds,calibrate


def split(x):
    values = logit((x+.5)/2001)
    s = np.sort(values,axis=1)
    left = s.cumsum(axis=1)[:,:-1]
    k = np.arange(1,s.shape[1])
    # Maximise explained sum of squares over all distinct ordered cuts.
    score = left**2/k+(s.sum(1)[:,None]-left)**2/(s.shape[1]-k)
    score[np.diff(s,axis=1)==0] = -np.inf
    best = score.argmax(axis=1)
    cut = s[np.arange(len(x)),best]
    return (values>cut[:,None]).reshape(-1,9,9)


def compare(p,x,rng):
    h = split(x)
    a = abs(x-500).argmin(axis=1)[:,None]
    counts = np.empty_like(a)
    y = enclosed(p>.3)
    record = []
    for i,grid in enumerate(h):
        c = propose(grid)
        ids = sorted(set(c.sites)|{int(a[i,0])})
        lookup = {site:j for j,site in enumerate(ids)}
        z = rng.random((len(ids),500))<p[i].ravel()[ids,None]
        counts[i,0] = z[lookup[a[i,0]]].sum()
        d,cost = sequential(c,z,lookup,500)
        record.append([y[i],c.enclosed,d,cost])
    selected,_ = calibrate(bounds(x,2000),a,bounds(counts,500),0)
    return np.column_stack((record,selected)).astype(np.int16)


def run(n=2000,k=1000):
    g,r,v = map(np.random.default_rng,np.random.SeedSequence(1058201).spawn(3))
    p = np.stack([field_for(g,'primary') for _ in range(n)])
    q = expit(logit(p)-g.uniform(0,LOG7,(n,1,1)))
    primary = compare(p,r.binomial(2000,q).reshape(n,81),v)
    g,r,u,v = map(np.random.default_rng,np.random.SeedSequence(1058202).spawn(4))
    grids = []
    while len(grids)<k:
        h = field_for(g,'primary')>.3
        if enclosed(h[None])[0]:
            grids.append(h)
    q = np.where(grids,.16,.025)
    x = r.binomial(2000,q).reshape(k,81)
    return primary,compare(q,x,u),compare(expit(logit(q)+LOG7),x,v)


def report(primary,a,b):
    for name,j in [('split',1),('verified',2),('selected',4)]:
        for case,rows in zip(('primary','A','B'),(primary,a,b)):
            y,d = rows[:,0],rows[:,j]
            cost = {1:0,2:rows[:,3].mean(),4:500}[j]
            print(name,case,'correct wrong abstain mean cost',(d==y).sum(),
                  ((d>=0)&(d!=y)).sum(),(d<0).sum(),round(cost,3))
        print(name,'both correct',((a[:,j]==a[:,0])&(b[:,j]==b[:,0])).sum())


if __name__=='__main__':
    data = run()
    report(*data)
    np.savez_compressed(ROOT/'follow.npz',primary=data[0],A=data[1],B=data[2])
