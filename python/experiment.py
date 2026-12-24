"""Synthetic identifiability controls and a paired spatial audit pilot."""
from math import comb
from pathlib import Path
import csv
import numpy as np
from scipy.ndimage import gaussian_filter

WORLDS = {"A": (20, 1.), "B": (5, 1.), "C": (20, .25), "D": (40, .125)}
SEED = 20261224

def accuracy(n):
    """Equal-prior Bayes accuracy, B/C/D, known reporting probabilities."""
    ps = [WORLDS[key][1] for key in 'BCD']
    return sum(max(comb(n,k)*p**k*(1-p)**(n-k) for p in ps)
               for k in range(n+1))/3

def minima(field):
    """H0 lower-star filtration, 4-neighbour graph. Oldest root survives."""
    h,w = field.shape
    z = field.ravel()
    parent = np.arange(z.size)
    active = np.zeros(z.size, bool)
    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    bars = []
    for i in np.argsort(z, kind='stable'):
        active[i] = True
        r,c = divmod(i,w)
        for j in (i-w if r else -1, i+w if r+1<h else -1,
                  i-1 if c else -1, i+1 if c+1<w else -1):
            if j < 0 or not active[j]:
                continue
            a,b = root(i), root(j)
            if a == b:
                continue
            if (z[a],a) > (z[b],b):
                a,b = b,a
            parent[b] = a
            if z[i] > z[b]:
                bars.append((float(z[i]-z[b]),int(b)))
    return [(float('inf'),int(z.argmin()))] + sorted(bars, reverse=True)

def select(y,rng):
    """Selectors see only counts and a random generator."""
    smooth = gaussian_filter(y.astype(float),1)
    rank = np.argsort(smooth.ravel(),kind='stable')
    a = rank[0]
    def xy(i):
        return np.array(divmod(i,y.shape[1]))
    b = next(j for j in rank if np.linalg.norm(xy(a)-xy(j))>=5)
    bars = minima(smooth)
    return dict(random=rng.choice(y.size,2,replace=False),
                raw=np.argsort(y.ravel(),kind='stable')[:2],
                smooth=rank[:2], spaced=[a,b],
                persistence=[a,bars[1][1] if len(bars)>1 else b])

def trial(rng,radius,ratio):
    coords = np.indices((25,25)).reshape(2,-1).T
    while True:
        centers = rng.integers(4,21,(2,2))
        if np.linalg.norm(centers[0]-centers[1])>=10:
            break
    masks = np.linalg.norm(coords[None,:,:]-centers[:,None,:],axis=2)<=radius
    # Index 0 has reduced reporting, index 1 has genuinely lower incidence.
    latent = np.where(masks[1],20*ratio,20.)
    reporting = np.where(masks[0],ratio,1.)
    y = rng.binomial(rng.poisson(latent),reporting).reshape(25,25)
    picks = select(y,rng)
    return {k:int(masks[0,v].any()) for k,v in picks.items()}

def run():
    rng = np.random.default_rng(SEED)
    rows = []
    for radius in (2,3):
        for ratio in (.25,.75):
            for i in range(500):
                rows.append(dict(radius=radius,ratio=ratio,replicate=i,
                                 **trial(rng,radius,ratio)))
    with Path('trials.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=list(rows[0]))
        out.writeheader()
        out.writerows(rows)
    print('Independent verified events and exact B/C/D accuracy')
    for n in [0,1,5,10,25,50,100]:
        print(n,round(accuracy(n),5))
    keys = list(rows[0])[3:]
    print('radius ratio n', *keys, 'paired H0-minus-spaced (approx 95% CI)')
    for start,stop in [(i,i+500) for i in range(0,2000,500)]+[(0,2000)]:
        group = rows[start:stop]
        x = np.array([[row[k] for k in keys] for row in group])
        d = x[:,-1]-x[:,-2]
        margin = 1.96*d.std(ddof=1)/len(d)**.5
        print(group[0]['radius'] if start or stop<2000 else 'all',
              group[0]['ratio'] if stop-start==500 else '-',len(d),
              *x.mean(0), *np.round([d.mean(),d.mean()-margin,d.mean()+margin],5))

if __name__ == '__main__':
    run()
