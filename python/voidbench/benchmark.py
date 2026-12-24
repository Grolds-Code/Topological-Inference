"""VoidBench 0.1. Run with python -m voidbench.benchmark."""
from pathlib import Path
from multiprocessing import Pool
import csv
import numpy as np
from scipy.ndimage import gaussian_filter
from .topology import diagram

OUT = Path(__file__).parent
SIZE = 17
Y,X = np.indices((SIZE,SIZE))
FAMILIES = ('clean','disk','pair','sparse','gradient','correlated',
            'crescent','overlap','moving','decoy')
METHODS = ('random','raw','smooth','spaced','scan','h0','h1','hybrid')
SEED = 87031


def simulate(family, i, split):
    # Independent streams for landscape, counts and potential audit outcomes.
    streams = np.random.SeedSequence([SEED,split,FAMILIES.index(family),i]).spawn(3)
    rng, counts, audit = map(np.random.default_rng,streams)
    expected = 22*np.exp(.65*(X-8)/8 + .25*np.sin(Y/3))
    if family=='sparse':
        expected *= .17
    background = gaussian_filter(rng.normal(size=X.shape),1.5)
    background /= background.std()
    latent = expected*np.exp((.32 if family=='correlated' else .10)*background)
    def center():
        return rng.integers(3,14,2)
    a,b = center()
    r = rng.uniform(2,3.5)
    def disk(u,v):
        return (X-u)**2+(Y-v)**2<=r*r
    mask = disk(a,b)
    if family=='clean':
        mask[:] = False
    elif family=='pair':
        mask |= disk(*center())
    elif family=='gradient':
        mask = X < rng.integers(2,6)
    elif family=='crescent':
        mask &= ~disk(a+2,b)
    elif family=='overlap':
        mask |= disk(a+3,b+1)
    elif family=='decoy':
        c,d = center()
        while (a-c)**2+(b-d)**2 < 49:
            c,d = center()
        latent[disk(c,d)] *= .4
    q = .4 if family=='decoy' else rng.uniform(.25,.75)
    # Reports from three periods pooled; target is the most recent footprint.
    observed = np.zeros_like(expected)
    for t in (-2,-1,0):
        affected = disk(a+t*2,b) if family=='moving' else mask
        observed += counts.poisson(latent*np.where(affected,q,1.))
    confirmed = audit.random(X.shape)<np.where(mask,.85,.03)
    return observed, expected*3, mask.ravel(), confirmed.ravel()


def rank_bars(bars,dim):
    return [b.vertex for b in sorted(bars,key=lambda b:b.birth-b.death) if b.dim==dim]


def strategy(y,e,rng,sigma,spacing):
    raw = y/e
    field = gaussian_filter(y,sigma)/gaussian_filter(e,sigma)
    rank = np.argsort(field.ravel(),kind='stable')
    xy = np.array(np.unravel_index(rank,y.shape)).T
    dist = np.linalg.norm(xy-xy[0],axis=1)
    spaced = [rank[0], rank[np.flatnonzero(dist>=spacing)[0]]]
    h0 = rank_bars(diagram(field),0)
    h1 = rank_bars(diagram(-field),1)
    def pair(indices):
        return list(dict.fromkeys(indices+spaced))[:2]
    # Poisson lower-tail log likelihood ratio on clipped circular windows.
    from scipy.ndimage import convolve
    scores = []
    for radius in (1,2,3):
        kernel = ((X-8)**2+(Y-8)**2<=radius**2)[8-radius:9+radius,8-radius:9+radius].astype(float)
        n,m = [convolve(v,kernel,mode='constant') for v in (y,e)]
        scores.append(np.where(n<m,m-n+n*np.log(np.maximum(n,1)/m),0))
    score = np.max(scores,axis=0)
    j = score.argmax()
    far = (X-X.flat[j])**2+(Y-Y.flat[j])**2>=spacing**2
    scan = [j,np.where(far,score,-1).argmax()]
    picks = [rng.choice(y.size,2,replace=False),np.argsort(raw.ravel(),kind='stable')[:2],
             rank[:2],spaced,scan,pair(h0),pair(h1),pair(h0[:1]+h1)]
    return np.array(picks), score.max(), len(h1)


def evaluate(job):
    family,i,split,sigma,spacing = job
    y,e,target,confirmed = simulate(family,i,split)
    rng = np.random.default_rng([SEED,split,i,99])
    picks,score,n = strategy(y,e,rng,sigma,spacing)
    hit = target[picks].any(axis=1)
    verified = (target & confirmed)[picks].any(axis=1)
    positive = confirmed[picks].any(axis=1)
    return [family,i,round(float(score),7),n,*map(int,hit),*map(int,verified),*map(int,positive)]


def run():
    # Split 0 tunes only on disk, pair, sparse and correlated landscapes.
    with Pool(4) as pool:
        tuning = []
        for sigma in (.7,1.2):
            for distance in (3,5,7):
                rows = pool.map(evaluate,[(f,i,0,sigma,distance) for f in
                                ('disk','pair','sparse','correlated') for i in range(40)])
                tuning.append((sum(r[7] for r in rows),sigma,distance))
        _,sigma,distance = max(tuning)
        null = pool.map(evaluate,[('clean',i,1,sigma,distance) for i in range(500)])
        threshold = float(np.quantile([r[2] for r in null],.95,method='higher'))
        rows = pool.map(evaluate,[(f,i,2,sigma,distance) for f in FAMILIES for i in range(1000)])
    header = ['family','id','scan_score','h1_count']+[m+'_'+k for k in
              ('hit','verified','positive') for m in METHODS]
    with (OUT/'trials.csv').open('w',newline='') as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print('Development (hits/160, sigma, spacing):',tuning)
    print('Selected:',sigma,distance,'clean calibration threshold:',threshold)
    print('Hit rates by method:',*METHODS)
    for family in FAMILIES:
        a = np.array([r[2:] for r in rows if r[0]==family])
        print(family,*a[:,2:10].mean(0),'alert',np.mean(a[:,0]>threshold))
    x = np.array([r[2:] for r in rows if r[0]!='clean'])
    print('All affected:',*x[:,2:10].mean(0))
    print('Confirmed true hits:',*x[:,10:18].mean(0))
    print('Fraction with <2 H1 bars:',np.mean(x[:,1]<2))
    print('Clean positive audits:',*np.array([r[-8:] for r in rows[:1000]]).mean(0))
    for j in (4,5,6,7):
        diff = (x[:,2+j]-x[:,5]).reshape(9,1000)
        se = np.sqrt(diff.var(1,ddof=1).sum()/1000)/9
        print(METHODS[j],'minus spaced',diff.mean(),'95% interval',diff.mean()-1.96*se,diff.mean()+1.96*se)


if __name__=='__main__':
    run()
