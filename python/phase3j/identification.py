"""Perfect-information identification. Site counts, not record counts."""
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_flow
from scipy.special import logit
from phase3g.study import graph
from phase3f.verify import propose
from phase3h.methods import interval


def shift_window(q,t=.30):
    """Enclosure iff the common log-odds correction lies in (left,right]."""
    if not 0<t<1 or not ((q>0)&(q<1)).all():
        raise ValueError('interior probabilities required')
    birth,death,_ = interval(logit(q))
    return logit(t)-death,logit(t)-birth


def minimum_sites(high):
    """Smallest decisive set assuming an oracle knows where to look."""
    claim = propose(high)
    if not claim.enclosed:
        # Either centre state rules out enclosure once the rest of a low escape is known.
        return 1 if claim.high[0] else len(claim.sites)-1
    size = high.size
    sink = size*2
    inf = size+1
    capacity = {}
    for i,js in enumerate(graph(len(high))):
        capacity[2*i,2*i+1] = 1 if high.flat[i] else inf
        for j in js:
            capacity[2*i+1,2*j] = inf
        if len(js)<4:
            capacity[2*i+1,sink] = inf
    rows,cols = zip(*capacity)
    mat = csr_matrix((list(capacity.values()),(rows,cols)),shape=(sink+1,sink+1))
    return 1+maximum_flow(mat,2*(size//2),sink).flow_value


if __name__=='__main__':
    i,j = np.indices((9,9))
    r = np.maximum(abs(i-4),abs(j-4))
    ring = r==2
    opened = ring.copy()
    opened[2,4] = False
    for name,h in [('ring',ring),('opened',opened),('nested',(r==1)|(r==3)),('solid',r<=2)]:
        print(name,minimum_sites(h))
    print('common shift interval',shift_window(np.where(ring,.16,.025)))
