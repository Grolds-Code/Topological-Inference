"""Run python -m phase3h.study from python/."""
from pathlib import Path
import numpy as np
from scipy.special import expit
from scipy.ndimage import gaussian_filter
from phase3d.bounds import enclosed
from phase3f.verify import propose,verify
from phase3g.study import generate,upper
from .methods import T,scout,marked,smooth

ROOT = Path(__file__).parent
CASES = ('primary','replicate','smooth','large','cluster','bias','double')
NAMES = ('fixed','recycle','unknown','marked','smooth','uniform','one_per_block')


def field_for(g,case):
    n = 13 if case=='large' else 9
    if case=='smooth':
        z = gaussian_filter(g.standard_normal((n,n)),1.2)
        return .06+.62*expit(2*(z-z.mean())/z.std())
    h,_ = generate(g,n)
    return np.where(h.reshape(n,n),g.uniform(.46,.68,(n,n)),g.uniform(.06,.19,(n,n)))


def stream(g,p,width,cluster):
    if cluster:
        q = g.beta(3*p[:,None],3*(1-p[:,None]),(len(p),(width+9)//10))
        psite = q.repeat(10,axis=1)[:,:width]
    else:
        psite = p[:,None]
    return g.random((len(p),width))<psite


def trial(case,g,first,last):
    p = field_for(g,case)
    n = len(p)
    truth = int(enclosed((p>T)[None])[0])
    q = p.copy()
    if case=='bias':
        a = q[1:-1,1:-1]
        a[:] = a/(7*(1-a)+a)
    cluster = case=='cluster'
    scale = 2 if case=='double' else 1
    cap,total = 810*scale,1960*scale
    prefix = stream(first,q.ravel(),50,cluster).cumsum(1,dtype=np.int16)
    old,u = scout(prefix,cap,True)
    new,v = scout(prefix,cap)
    idx = np.arange(n*n)
    m = cap//len(idx)+(idx<cap%len(idx))
    raw = (prefix[idx,m-1]/m).reshape(n,n)
    base = propose(old>T)
    claims = [base,base,propose(new>T),marked(new),propose(smooth(raw)>T),propose(raw>T)]
    spent = [u,u,v,v,cap,cap]
    if cluster:
        claims.append(claims[3])
        spent.append(v)
    # Only generate the union of queried sites. Prefixes are independent of scouting.
    sizes = [(total-(cap if i==0 else spent[i]))//len(c.sites) for i,c in enumerate(claims)]
    sites = sorted(set().union(*(c.sites for c in claims)))
    lookup = {j:i for i,j in enumerate(sites)}
    events = stream(last,q.ravel()[sites],max(sizes),cluster)
    sums = events.cumsum(1,dtype=np.int16)
    out = [truth]
    for i,(c,k) in enumerate(zip(claims,sizes)):
        ix = [lookup[j] for j in c.sites]
        if i==6:
            x = events[ix,:10*(k//10):10].sum(1)
            d = verify(c,x,k//10) if k>=10 else -1
        else:
            d = verify(c,sums[ix,k-1],k)
        out.extend([d,spent[i],len(ix),k,int(c.enclosed)])
    return out


def simulate(case,count):
    streams = tuple(map(np.random.default_rng,np.random.SeedSequence(836101+CASES.index(case)).spawn(3)))
    return np.array([trial(case,*streams) for _ in range(count)],dtype=np.int16)


def report(case,a):
    y = a[:,0]
    d = a[:,1::5]
    print(case,len(a),'enclosed',sum(y.astype(int)))
    print('policy TP TN wrong abstain wrong/answered wrong_upper mean_scout mean_total')
    for i,(name,r) in enumerate(zip(NAMES,d.T)):
        w = ((r>=0)&(r!=y)).sum()
        cost = a[:,2+5*i]+a[:,3+5*i]*a[:,4+5*i]
        assert cost.max()<=(3920 if case=='double' else 1960)
        print(name,((r==1)&(y==1)).sum(),((r==0)&(y==0)).sum(),w,(r<0).sum(),
              round(w/(r>=0).sum(),6) if (r>=0).any() else 'NA',round(upper(w,len(a)),7),
              round(a[:,2+5*i].mean(),2),round(cost.mean(),2))
    for i,j in [(1,0),(2,1),(3,2),(3,0)]:
        delta = (d[y==1,i]==1).astype(float)-(d[y==1,j]==1)
        mean = delta.mean()
        margin = 1.96*delta.std(ddof=1)/np.sqrt(len(delta))
        print(NAMES[i],'-',NAMES[j], 'gain/lower/upper pp',*np.round(100*np.array([mean,mean-margin,mean+margin]),4))
    if case in CASES[:2]:
        w = ((d[:,3]>=0)&(d[:,3]!=y)).sum()
        print('pass',bool(mean-margin>0 and upper(w,len(a))<.05))


if __name__=='__main__':
    data = {}
    for case in CASES:
        data[case] = simulate(case,4000 if case in CASES[:2] else 1000)
        report(case,data[case])
    np.savez_compressed(ROOT/'records.npz',**data)
