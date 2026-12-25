"""Weighted high-vertex separator and centre cost via a sparse path-potential LP."""
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
from phase3g.bounds import kl
from phase3g.study import graph
from .methods import interval,T


def bound(p,success=.90,error=.05):
    birth,death,_ = interval(p)
    if not (0<success<1 and 0<error<success and birth<T<death and
            (p>0).all() and (p<1).all()):
        raise ValueError('requires an enclosed interior map with centre strictly below threshold')
    n = len(p)
    c = p.size//2
    adj = graph(n)
    high = np.flatnonzero(p.ravel()>T)
    ix = {v:p.size+j for j,v in enumerate(high)}
    # Potential at j cannot increase from i by more than the length on j.
    rows,cols,vals = [],[],[]
    row = 0
    for i,js in enumerate(adj):
        for j in js:
            for k,value in [(i,-1),(j,1)]+([(ix[j],-1)] if j in ix else []):
                rows.append(row)
                cols.append(k)
                vals.append(value)
            row += 1
    costs = np.r_[np.zeros(p.size),[1/kl(p.flat[j],T) for j in high]]
    limits = [(0,1)]*len(costs)
    limits[c] = (0,0)
    for i,js in enumerate(adj):
        if len(js)<4:
            limits[i] = (1,1)
    mat = coo_matrix((vals,(rows,cols)),shape=(row,len(costs)))
    result = linprog(costs,A_ub=mat,b_ub=np.zeros(row),bounds=limits,method='highs')
    if not result.success:
        raise RuntimeError(result.message)
    scale = kl(success,error)
    return scale/kl(birth,T),scale*result.fun


if __name__=='__main__':
    i,j = np.indices((9,9))
    r = np.maximum(abs(i-4),abs(j-4))
    for low,high in [(.125,.5),(.28,.32)]:
        for shape in [r==2,(r==1)|(r==3)]:
            centre,cut = bound(np.where(shape,high,low))
            print(low,high,shape.sum(),'high sites, centre, separator, total',
                  *np.round([centre,cut,centre+cut],4))
