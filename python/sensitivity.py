"""Post hoc check of minimum spacing on the original simulated maps."""
import numpy as np
import experiment as ex
original = ex.select
def alternatives(y,rng):
    # Consume the same random choice as the original run.
    rng.choice(y.size,2,replace=False)
    rank = np.argsort(ex.gaussian_filter(y.astype(float),1).ravel(),kind='stable')
    xy = np.array(np.unravel_index(rank,y.shape)).T
    d = np.linalg.norm(xy-xy[0],axis=1)
    return {k:[rank[0],rank[np.argmax(d>=k)]] for k in [2,3,4,5,6,8,10]}
if __name__=='__main__':
    ex.select = alternatives
    rng = np.random.default_rng(ex.SEED)
    rows = [ex.trial(rng,r,q) for r in (2,3) for q in (.25,.75) for _ in range(500)]
    for k in rows[0]:
        print(k,np.mean([row[k] for row in rows]))
