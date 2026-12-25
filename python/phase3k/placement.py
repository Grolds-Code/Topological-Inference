"""Graph certificates from proposed labels, including restricted location sets."""
from functools import lru_cache
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_flow,breadth_first_order
from phase3g.study import graph
from phase3j.path_check import reduced
from phase3f.verify import Claim,propose


@lru_cache(None)
def network(n):
    size = n*n
    sink = 2*size
    edges = [(2*i,2*i+1) for i in range(size)]
    for i,adj in enumerate(graph(n)):
        edges.extend((2*i+1,2*j) for j in adj)
        if len(adj)<4:
            edges.append((2*i+1,sink))
    row,col = np.array(edges).T
    return row,col


def separator(high):
    n = len(high)
    size = high.size
    centre = size//2
    sink = 2*size
    row,col = network(n)
    cap = np.full(len(row),size+1,dtype=np.int32)
    cap[:size] = np.where(high.ravel(),1,size+1)
    net = csr_matrix((cap,(row,col)),shape=(sink+1,sink+1))
    flow = maximum_flow(net,2*centre,sink)
    if flow.flow_value>size:
        return None
    residual = net-flow.flow
    residual.eliminate_zeros()
    reach = np.zeros(sink+1,bool)
    reach[breadth_first_order(residual,2*centre,return_predecessors=False)] = True
    cut = tuple(np.flatnonzero(reach[:sink:2]&~reach[1:sink:2]))
    assert len(cut)==flow.flow_value
    return cut


def plan(high,allowed=None,frontier=False):
    """Minimum cardinality for unrestricted or allowed sites on the proposed map."""
    if high.dtype!=bool or high.ndim!=2 or high.shape[0]!=high.shape[1] or len(high)%2!=1 or len(high)<3:
        raise ValueError('odd square boolean array, side at least three')
    c = high.size//2
    if allowed is None:
        allowed = np.ones_like(high)
    if allowed.shape!=high.shape or allowed.dtype!=bool:
        raise ValueError('mask must match the grid')
    if high.flat[c] and allowed.flat[c]:
        return Claim(False,(c,),(True,))
    blocked = high|~allowed
    blocked.flat[c] = False
    path = propose(blocked)
    if not path.enclosed:
        return reduced(path)
    if not allowed.flat[c]:
        return None
    potential = high&allowed
    if frontier:
        claim = propose(potential)
        return claim if claim.enclosed else None
    if not propose(potential).enclosed:
        return None
    cut = separator(potential)
    return Claim(True,(c,*cut),(False,)+(True,)*len(cut))


@lru_cache(None)
def farthest(n,k):
    ids = np.arange(n*n)
    dist = np.full(n*n,2*n)
    i = n*n//2
    chosen = []
    for _ in range(k):
        chosen.append(i)
        dist = np.minimum(dist,abs(ids//n-i//n)+abs(ids%n-i%n))
        i = int(dist.argmax())
    return tuple(chosen)
