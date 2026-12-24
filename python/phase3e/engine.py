"""State (s,v) records queried bits and the subset certified passable."""
from functools import lru_cache
import numpy as np
from phase3d.bounds import enclosed


@lru_cache(None)
def index(n):
    full=(1<<n)-1
    masks=np.arange(full+1)
    bits=1<<np.arange(n)
    return full,masks,bits,[(s,masks[(masks&s)==masks],np.flatnonzero((bits&s)==0))
                            for s in range(full,-1,-1)]


def weights(p):
    _,m,b,_=index(len(p))
    return np.where(m[:,None]&b,p,1-p).prod(1)


def truth(grid,sites):
    _,m,b,_=index(len(sites))
    x=np.tile(grid.ravel(),(len(m),1))
    x[:,sites]=(m[:,None]&b)>0
    return ~enclosed(~x.reshape(-1,5,5))


def catalogue():
    for f in range(3):
        for i in range(40):
            rng=np.random.default_rng([331705,f,i])
            while True:
                grid=np.zeros((5,5),bool)
                grid[2,2]=True
                if f==0:
                    sites=np.array([2,7,10,11,13,14,17,22])
                elif f==1:
                    grid=rng.random((5,5))<.40
                    grid[2,2]=True
                    sites=np.sort(rng.choice(np.delete(np.arange(25),12),8,replace=False))
                else:
                    rim=np.flatnonzero(np.maximum(*np.abs(np.indices((5,5))-2))==2)
                    grid.flat[rng.choice(rim,2,replace=False)]=True
                    sites=np.array([6,7,8,11,13,16,17,18])
                grid.flat[sites]=False
                y=truth(grid,sites)
                if sum((y!=y[np.arange(256)^b]).any() for b in 1<<np.arange(8))>=4:
                    break
            yield ('spokes','mixed','exits')[f],i,grid,sites,y,rng.uniform(.15,.85,8),rng.integers(1,6,8)


def solve(y,p,c):
    """Monotone truth table indexed by passable subset. Exact expected costs."""
    n=len(p)
    full,m,b,states=index(n)
    assert len(y)==full+1 and all((y<=y[m|j]).all() for j in b)
    # Dense array addresses (queried mask, open mask). Only 3**n entries used.
    val=np.zeros((full+1,full+1))
    prob=np.zeros_like(val)
    prob[full]=y
    w=weights(p)
    costs=np.zeros((2,full+1))
    order=np.zeros((2,full+1),int)
    paths=m[y & np.array([all(not y[v^j] for j in b if v&j) for v in m])]
    certificate=np.full(full+1,np.inf)
    price=((m[:,None]&b)>0)@c
    tables={k:np.full((full+1,full+1),-1,np.int8) for k in ('adaptive','pivotal','path')}
    for s,v,avail in states:
        unknown=full^s
        live=y[v]!=y[v|unknown]
        certificate=np.minimum(certificate,np.where(y[m&s]==y[(m&s)|unknown],price[s],np.inf))
        if not len(avail):
            continue
        children=(s|b[avail])[:,None]
        open_v=v[None,:]|b[avail,None]
        closed=prob[children,v]
        opened=prob[children,open_v]
        prob[s,v]=(closed+p[avail,None]*(opened-closed))[0]
        candidate=c[avail,None]+(1-p[avail,None])*val[children,v]+p[avail,None]*val[children,open_v]
        val[s,v]=np.where(live,candidate.min(0),0.)
        tables['adaptive'][s,v[live]]=avail[candidate[:,live].argmin(0)]
        influence=opened-closed
        tables['pivotal'][s,v[live]]=avail[(influence[:,live]/c[avail,None]).argmax(0)]
        mass=np.bincount(m&s,weights=w,minlength=full+1)[v]
        relevant=(influence>1e-12)&live
        due=np.vstack([np.full(len(avail),mass[live].sum()),relevant@mass])
        choices=due*c[avail]+costs[:,s|b[avail]]
        costs[:,s]=choices.min(1)
        order[:,s]=avail[choices.argmin(1)]
        for a in v[live]:
            feasible=paths[(paths&(s^a))==0]&unknown
            path=feasible[np.argmin(price[feasible])]
            options=np.flatnonzero(path&b)
            tables['path'][s,a]=options[np.argmin(c[options]/(1-p[options]))]
    for r,key in enumerate(('fixed','priority')):
        s=0
        seq=[]
        for _ in range(n):
            j=order[r,s]
            s|=1<<j
            seq.append(int(j))
        tables[key]=seq
    tables['cheap']=list(map(int,np.argsort(c,kind='stable')))
    return tables, np.array([val[0,0],*costs[:,0],w@certificate])


def tree(y,policy,n):
    """Compile only reached nodes. Skip iff variable cannot matter in any completion."""
    full,m,b,_=index(n)
    skip=isinstance(policy,tuple)
    def build(s,v):
        if y[v]==y[v|(full^s)]:
            return int(y[v])
        if isinstance(policy,np.ndarray):
            j=int(policy[s,v])
        else:
            j=next(i for i in policy if not s&b[i] and
                   (not skip or (y[(m&(full^s))|v]!=y[((m&(full^s))|v)^b[i]]).any()))
        assert j>=0 and not s&b[j]
        return j,build(s|b[j],v),build(s|b[j],v|b[j])
    return build(0,0)


def evaluate(t,y,p,c,channel=None):
    """Integrate over every ground truth and reachable result sequence."""
    _,m,b,_=index(len(p))
    w=weights(p)
    passes=(m[:,None]&b)>0
    if channel is None:
        no,yes,effort=~passes,passes,np.ones_like(passes)
    else:
        obs=channel[passes.astype(int)]
        no,yes,effort=obs[:,:,0],obs[:,:,1],obs[:,:,2]
    out=np.zeros(3)
    def visit(node,mass):
        if type(node)==int:
            out[1]+=mass.sum()
            out[2]+=mass[y!=node].sum()
            return
        j,left,right=node
        out[0]+=c[j]*(mass@effort[:,j].astype(float))
        visit(left,mass*no[:,j])
        visit(right,mass*yes[:,j])
    visit(t,w)
    return out
