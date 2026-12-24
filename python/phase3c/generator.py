"""v0.2 simulate with reduction and true final expected reports exposed to evaluator only."""
import numpy as np
from scipy.ndimage import gaussian_filter
from voidbench_v02.methods import X,Y,N


FAMILIES = 'disk edge crescent winding irregular sparse correlated moving clean clean_correlated'.split()
SEED = 260024


def simulate(f,i,split):
    streams = np.random.SeedSequence([SEED,split,FAMILIES.index(f),i]).spawn(3)
    g,c,policy = map(np.random.default_rng,streams)
    def noise(s):
        a = gaussian_filter(g.normal(size=X.shape),s)
        return (a-a.mean())/a.std()
    exposure = (3 if f=='sparse' else 19)*np.exp(.45*noise(2))
    risk = .35 if 'correlated' in f else .12
    base = exposure*np.exp(risk*noise(1.4)-risk**2/2)
    e = exposure*np.exp(.16*noise(1)-.16**2/2)
    proxy = np.broadcast_to(e,(3,N,N))
    strength = g.uniform(.25,.7)
    centers = [(g.integers(2,5),g.integers(4,11)),(g.integers(10,13),g.integers(4,11))]
    masks = np.zeros((3,2,N,N),bool)
    for k,(x,y) in enumerate(centers):
        dx,dy = X-x,Y-y
        r = g.uniform(1.65,2.7)
        shape = dx**2+dy**2<=r*r
        if f=='edge':
            shape = (X-14*k)**2+dy**2<=r*r*1.6
        elif f=='crescent':
            shape &= (dx-1.6)**2+dy**2>r*r
        elif f=='winding':
            shape = (abs(dy)<=4)&(abs(dx-1.4*np.sin(dy+g.uniform(-2,2)))<=.8)
        elif f=='irregular':
            shape = dx**2+dy**2<=r*r*np.clip(1+.55*noise(.85),.3,1.8)
        elif f.startswith('clean'):
            shape = np.zeros_like(X,bool)
        for t in range(3):
            current = dx**2+(dy+t-2)**2<=r*r if f=='moving' else shape
            masks[t,k] = current & ((X<7) if k==0 else (X>7))
    if g.integers(2):
        masks = masks.transpose(0,1,3,2)
    if g.integers(2):
        masks = masks[:,:,::-1,:]
    assert not (masks[:,0]&masks[:,1]).any()
    assert f.startswith('clean') or masks.any(axis=(2,3)).all()
    # Either world has this same observed intensity, by Poisson thinning.
    mu = base*np.where(masks.any(axis=1),strength,1.)
    return c.poisson(mu),proxy,masks[-1].reshape(2,-1),policy,strength,mu[-1]


