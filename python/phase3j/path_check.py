"""Remove the redundant low centre check only on an escape certificate."""
import numpy as np
from phase3f.verify import Claim
from .study import ROOT,field_for,enclosed,scout,propose,sequential


def reduced(c):
    if c.enclosed or c.high[0]:
        return c
    return Claim(False,c.sites[1:],c.high[1:])


def run(n=2000):
    g,s,v = map(np.random.default_rng,np.random.SeedSequence(1058301).spawn(3))
    rows = []
    for _ in range(n):
        p = field_for(g,'primary')
        row = [int(enclosed((p>.30)[None])[0])]
        x = (s.random((81,50))<p.ravel()[:,None]).cumsum(1)
        plans = []
        for B in (500,1960):
            f,u = scout(x,5*((810*B)//(1960*5)))
            plans.append((propose(f>.30),u,B))
        ids = sorted(set(plans[0][0].sites+plans[1][0].sites))
        events = v.random((len(ids),1960))<p.ravel()[ids,None]
        lookup = {i:j for j,i in enumerate(ids)}
        for c,u,B in plans:
            for a in (c,reduced(c)):
                decision,cost = sequential(a,events,lookup,B-u)
                row.extend([decision,u+cost])
        rows.append(row)
    return np.array(rows,dtype=np.int16)


def report(a):
    y = a[:,0]
    for j,B in [(1,500),(5,1960)]:
        d,c,r,k = a[:,j:j+4].T
        for name,answer,cost in [('original',d,c),('reduced',r,k)]:
            print(B,name,'correct wrong abstain mean draws',(answer==y).sum(),
                  ((answer>=0)&(answer!=y)).sum(),(answer<0).sum(),cost.mean())
        print('gains losses',((r==y)&(d!=y)).sum(),((d==y)&(r!=y)).sum())


if __name__=='__main__':
    a = run()
    np.savez_compressed(ROOT/'path.npz',records=a)
    report(a)
