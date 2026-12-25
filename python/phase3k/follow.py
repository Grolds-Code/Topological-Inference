"""New-seed comparison against pruning, and scale diagnostics."""
import numpy as np
from phase3f.verify import Claim,propose
from .study import ROOT,fields,split,enclosed,plan,verify


def prune(grid):
    claim = plan(grid,frontier=True)
    if not claim.enclosed:
        return claim
    keep = np.zeros_like(grid)
    keep.flat[list(claim.sites[1:])] = True
    for i in sorted(claim.sites[1:]):
        keep.flat[i] = False
        if not propose(keep).enclosed:
            keep.flat[i] = True
    cut = tuple(np.flatnonzero(keep))
    return Claim(True,(grid.size//2,*cut),(False,)+(True,)*len(cut))


def run(n,count):
    g,r,v = map(np.random.default_rng,np.random.SeedSequence(1169201+int(n==31)).spawn(3))
    rows = []
    for _ in range(count):
        p,q = fields(g,n,'primary')
        grid = split(r.binomial(2000,q).reshape(1,-1))[0]
        y = enclosed((p>.3)[None])[0]
        draws = v.random((p.size,750))<p.ravel()[:,None]
        row = [y]
        if n==9:
            arms = [(plan(grid,frontier=True),14),(prune(grid),14),(plan(grid),14)]
        else:
            claims = (plan(grid),plan(p>.30))
            arms = [(c,k) for k in (14,24,40) for c in claims]
        for c,k in arms:
            row.extend([len(c.sites),*verify(grid,c,draws,k)[:4]])
        rows.append(row)
    return np.array(rows,dtype=np.int16)


def report(a,b):
    print('arm feasible TP TN wrong abstain mean_draws')
    for data,labels in [(a,['frontier','prune','minimum']),
                        (b,[s+str(k) for k in (14,24,40) for s in ('routine','oracle')])]:
        y = data[:,0]
        print('maps',len(y),'enclosed',y.sum())
        for i,label in enumerate(labels):
            size,d,visits,cost,f = data[:,1+5*i:6+5*i].T
            print(label,f.sum(),((y==1)&(d==1)).sum(),((y==0)&(d==0)).sum(),
                  ((d>=0)&(d!=y)).sum(),(d<0).sum(),round(cost.mean(),2))
    print('shorter vs prune, equal, longer',(a[:,11]<a[:,6]).sum(),(a[:,11]==a[:,6]).sum(),
          (a[:,11]>a[:,6]).sum())
    good = a[:,12]==a[:,0]
    for j in (2,7):
        other = a[:,j]==a[:,0]
        print('minimum wins losses vs',j,(good&~other).sum(),(~good&other).sum())


if __name__=='__main__':
    a,b = run(9,2000),run(31,500)
    report(a,b)
    np.savez_compressed(ROOT/'follow.npz',pruning=a,scale=b)
