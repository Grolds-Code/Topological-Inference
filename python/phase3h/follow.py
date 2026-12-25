"""Prospectively fixed hybrid after inspecting both initial runs."""
import numpy as np
from .study import field_for, stream, ROOT, enclosed, upper
from .methods import T, scout, propose, marked
from phase3f.verify import verify


def run(count):
    g,first,last = map(np.random.default_rng,np.random.SeedSequence(836201).spawn(3))
    records = []
    for _ in range(count):
        p = field_for(g,'primary')
        truth = int(enclosed((p>T)[None])[0])
        seen = set()
        prefix = stream(first,p.ravel(),50,False).cumsum(1)
        f,used = scout(prefix,810,visited=seen)
        a,b = propose(f>T),marked(f)
        assert a.enclosed==b.enclosed
        claims = (a,b,b if a.enclosed else a)
        sizes = [(1960-used)//len(c.sites) for c in claims]
        sites = sorted(set(a.sites)|set(b.sites))
        draws = stream(last,p.ravel()[sites],max(sizes),False).cumsum(1)
        row = [truth]
        for c,m in zip(claims,sizes):
            x = draws[[sites.index(i) for i in c.sites],m-1]
            unvisited = -1 if c.enclosed or any(c.high) else int(bool(set(c.sites)-seen))
            row.extend([verify(c,x,m),unvisited])
        records.append(row)
    return np.asarray(records,dtype='i1')


def report(a):
    y = a[:,0]
    print('maps',len(a),'enclosed',y.sum())
    print('policy correct TP TN wrong abstain unvisited paths')
    for i,name in enumerate(('unknown','marked','hybrid')):
        d,u = a[:,1+2*i:3+2*i].T
        w = ((d>=0)&(d!=y)).sum()
        print(name,(d==y).sum(),((d==1)&(y==1)).sum(),((d==0)&(y==0)).sum(),
              w,(d<0).sum(),(u==1).sum(),(u>=0).sum())
    delta = (d==y).astype(float)-(a[:,1]==y)
    h = 1.96*delta.std(ddof=1)/np.sqrt(len(y))
    print('gain/lower/upper pp',*np.round(np.array([delta.mean(),delta.mean()-h,delta.mean()+h])*100,5))
    print('wrong upper',upper(w,len(y)),'pass',bool(delta.mean()>h and upper(w,len(y))<.05))


if __name__=='__main__':
    a = run(4000)
    a.tofile(ROOT/'follow.bin')
    report(a)
