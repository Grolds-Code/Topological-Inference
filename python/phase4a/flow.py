"""Single-commodity rooted flow baseline. Independent of the completion oracle."""
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import coo_matrix


def distance(adj, targets, live, hidden, yes, no):
    """Minimise changed answers for mutually disjoint requested yes and no sets."""
    live,hidden,yes,no = map(set,(live,hidden,yes,no))
    if live & hidden or yes & no or not (yes | no)<=live:
        raise ValueError('invalid state')
    nodes = live | hidden
    n = len(adj)
    arcs = [(i,j) for i in nodes for j in adj[i] if j in nodes]
    arcs.extend((n,j) for j in targets if j in nodes)
    size = n+len(arcs)
    coeff,limits = [],[]
    def add(terms,lo,hi):
        coeff.extend((len(limits),k,v) for k,v in terms)
        limits.append((lo,hi))

    conservation = {i:[(i,-1)] for i in nodes}
    for k,(i,j) in enumerate(arcs,n):
        conservation[j].append((k,1))
        add([(k,1),(j,-n)],-np.inf,0)
        if i!=n:
            conservation[i].append((k,-1))
            add([(k,1),(i,-n)],-np.inf,0)
            if j in live:
                add([(i,1),(j,-1)],-np.inf,0)
    for i,terms in conservation.items():
        add(terms,0,0)
        if i in live and i in targets:
            add([(i,1)],1,1)
    c = np.zeros(size)
    c[list(yes)] = -1
    c[list(no)] = 1
    ub = np.full(size,float(n))
    ub[:n] = 0
    ub[list(nodes)] = 1
    row,col,val = zip(*coeff)
    matrix = coo_matrix((val,(row,col)),shape=(len(limits),size))
    result = milp(c, integrality=np.arange(size)<n, bounds=Bounds(0,ub),
                  constraints=LinearConstraint(matrix,*zip(*limits)),
                  options={'mip_rel_gap':0.0})
    if result.status!=0 or result.mip_gap>1e-8:
        raise RuntimeError(result.message)
    return round(result.fun)+len(yes)
