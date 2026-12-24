"""Post hoc matched exterior comparison and location-bias challenge."""
from multiprocessing import Pool
import numpy as np
from scipy.ndimage import gaussian_filter
from .study import simulate, FAMILIES, SEED
from .methods import lifetimes, distance, X, Y
from .analysis import score, contrast, read


def compare(job):
    f,i,fresh = job
    if fresh:
        # Uniform centre positions subject only to non-overlap. Allow clipping.
        g = np.random.default_rng([SEED,45,i])
        centers = g.choice(225,2,replace=False)
        while distance(centers[0]).flat[centers[1]]<=16:
            centers = g.choice(225,2,replace=False)
        m = np.array([distance(j)<=4 for j in centers]).reshape(2,-1)
        e = np.full((15,15),19.)
        y = g.poisson(np.where(m.any(0).reshape(15,15),.45,1.)*e)
    else:
        ys,es,m,_ = simulate(f,i,1)
        y,e = ys[-1],es[-1]
    z = gaussian_filter(y.astype(float),1)/gaussian_filter(e,1)
    a = z.argmin()
    far = np.where(distance(a)>=16,z,np.inf).argmin()
    life = lifetimes(z,True)
    life.pop(a,None)
    depth = min(life,key=lambda j:(z.flat[j],j)) if life else far
    pers = min(life,key=lambda j:(-life[j],j)) if life else far
    hits = m[:,np.array([[a,depth],[a,pers],[a,far]])].sum(2)
    return (hits[0]*3+hits[1]).tolist()


def run():
    _,x = read()
    with Pool(6) as pool:
        rows = np.array(pool.map(compare,[(f,i,False) for f in FAMILIES[:8] for i in range(5000)]
                                  +[('fresh',i,True) for i in range(5000)],chunksize=80))
    assert np.array_equal(rows[:40000,1],x[:8,:,-4].ravel())
    assert np.array_equal(rows[:40000,2],x[:8,:,-8].ravel())
    v = score(rows).reshape(9,5000,3)
    print('Expected confirmation (%): exterior depth, exterior persistence, spaced')
    for f,row in zip(FAMILIES[:8]+['fresh'],v):
        print(f,*np.round(100*row.mean(0),5))
    print('Original affected maps',*np.round(100*v[:8].mean((0,1)),5))
    for sub in (v[:8],v[8:]):
        print('Persistence minus matched depth (pp)',*np.round(100*contrast(sub[:,:,1]-sub[:,:,0]),5))


if __name__=='__main__':
    run()
