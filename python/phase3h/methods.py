from functools import lru_cache
from heapq import heappop, heappush
import numpy as np
from scipy.ndimage import binary_propagation, binary_dilation
from phase3g.study import graph, A, B
from phase3f.verify import Claim, propose

T = .30


def scout(prefix, cap, known=False, visited=None):
    n = int(np.sqrt(len(prefix)))
    adj = graph(n)
    queue = [n*n//2]
    seen = set(queue)
    rate = np.zeros(n*n)
    used = 0
    for i in queue:
        for m in range(5,51,5):
            if used == cap:
                return rate.reshape(n,n),used
            if visited is not None:
                visited.add(i)
            x = int(prefix[i,m-1])
            used += 5
            score = x*A+(m-x)*B
            if (abs(score)>=4 if known else (x-T*m)**2>=4*m*T*(1-T)):
                break
        rate[i] = float(score>0) if known else x/m
        if rate[i]<=T:
            if len(adj[i])<4:
                break
            for j in adj[i]:
                if j not in seen:
                    queue.append(j)
                    seen.add(j)
    return rate.reshape(n,n),used


def interval(field):
    """Birth, boundary merge and one minimax path in a vertex sublevel filtration."""
    n = len(field)
    if field.shape!=(n,n) or n%2==0 or not np.isfinite(field).all():
        raise ValueError('finite odd square required')
    adj = graph(n)
    c = field.size//2
    f = field.ravel()
    queue = [(f[c],c)]
    dist = {c:f[c]}
    parent = {c:None}
    while queue:
        level,i = heappop(queue)
        if level>dist[i]:
            continue
        if len(adj[i])<4:
            path = []
            while i is not None:
                path.append(i)
                i = parent[i]
            return f[c],level,tuple(reversed(path))
        for j in adj[i]:
            d = max(level,f[j])
            if d<dist.get(j,np.inf):
                dist[j] = d
                parent[j] = i
                heappush(queue,(d,j))


def marked(field):
    birth,death,path = interval(field)
    if birth>T:
        return propose(field>T)
    if death<=T:
        return Claim(False,path,(False,)*len(path))
    seed = np.zeros_like(field,bool)
    c = field.size//2
    seed.flat[c] = True
    options = []
    for t in np.unique(np.r_[T,field[(field>T)&(field<death)]]):
        region = binary_propagation(seed,mask=field<=t)
        edge = binary_dilation(region)&~region
        sites = tuple(np.flatnonzero(edge))
        options.append((len(sites),-field[edge].min(),t,sites))
    front = min(options)[-1]
    return Claim(True,(c,*front),(False,)+(True,)*len(front))


@lru_cache(None)
def matrices(n):
    w = np.zeros((n*n,n*n))
    for i,js in enumerate(graph(n)):
        w[i,list(js)] = 1
    degree = w.sum(axis=1)
    lap = np.diag(degree)-w
    identity = np.eye(n*n)
    models = [identity]
    cv = [w/degree[:,None]]
    for strength in [.05,.25,1.,4.,16.]:
        h = np.linalg.inv(identity+strength*lap)
        diag = np.diag(h)
        models.append(h)
        cv.append((h-np.diag(diag))/(1-diag[:,None]))
    return np.stack(models),np.stack(cv)


def smooth(field):
    models,cv = matrices(len(field))
    f = field.ravel()
    losses = ((cv@f-f)**2).mean(axis=1)
    return (models[losses.argmin()]@f).reshape(field.shape)
