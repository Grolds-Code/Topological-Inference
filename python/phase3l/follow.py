"""Check the local proposal guard on fresh maps."""
import numpy as np
from .study import ROOT,generate,locate,verify,enclosed


def run(case,count):
    g,r,v = map(np.random.default_rng,np.random.SeedSequence(1270201+int(case=='remote')).spawn(3))
    records = []
    for _ in range(count):
        p,q = generate(g,case)
        x = r.binomial(2000,q)
        def read(w):
            a = (31-w)//2
            return x[a:a+w,a:a+w]
        plans = [locate(read,31,(31,),24),locate(read,31,(9,17,31),24),
                 locate(read,31,(9,17,31),24,require_high=True)]
        ids = sorted(set().union(*(c.sites for c,w in plans)))
        draws = {i:v.random(750)<p.flat[i] for i in ids}
        row = [enclosed((p>.30)[None])[0]]
        for c,w in plans:
            d,k,b,_,_ = verify(np.zeros_like(p,bool),c,draws,24)
            invalid = w<31 and any((p.flat[i]>.30)!=h for i,h in zip(c.sites,c.high))
            row.extend([d,w,k,b,invalid])
        records.append(row)
    return np.asarray(records,dtype=np.int16)


def report(case,a):
    y = a[:,0]
    print(case,len(y),'enclosed',y.sum())
    print('arm correct wrong abstain summaries visits draws early invalid_early')
    for j,name in enumerate(['full','nested','guarded']):
        d,w,k,b,bad = a[:,1+5*j:6+5*j].T
        print(name,(d==y).sum(),((d>=0)&(d!=y)).sum(),(d<0).sum(),
              (w*w).mean(),k.mean(),b.mean(),(w<31).sum(),bad.sum())
    baseline = a[:,6]==y
    guarded = a[:,11]==y
    print('guard gains losses',(guarded&~baseline).sum(),(~guarded&baseline).sum())


if __name__=='__main__':
    data = {}
    for case in ['primary','remote']:
        data[case] = run(case,500)
        report(case,data[case])
    np.savez_compressed(ROOT/'follow.npz',**data)
