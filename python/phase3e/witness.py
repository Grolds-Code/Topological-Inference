"""Exploratory check of the largest observed priority gap. All 8! orders."""
from itertools import permutations
import numpy as np
from .engine import catalogue,solve,weights,tree,evaluate


def run():
    f,i,grid,sites,y,p,c=next(x for x in catalogue() if x[:2]==('exits',24))
    ids=np.arange(256)
    bits=1<<np.arange(8)
    w=weights(p)
    prices=np.zeros((256,8))
    for j,b in enumerate(bits):
        # A variable matters after observing prefix S iff some pivotal
        # completion agrees with the observed values on S.
        witnesses=ids[y!=y[ids^b]]
        for s in ids[(ids&b)==0]:
            prices[s,j]=c[j]*w[np.isin(ids&s,witnesses&s)].sum()
    seq=np.array(list(permutations(range(8))))
    prefixes=np.column_stack([np.zeros(len(seq),int),np.cumsum(bits[seq[:,:-1]],axis=1)])
    totals=prices[prefixes,seq].sum(1)
    policy,opt=solve(y,p,c)
    assert abs(totals.min()-opt[2])<1e-10
    assert abs(evaluate(tree(y,policy['adaptive'],8),y,p,c)[0]-opt[0])<1e-10
    print('exits 24, + known passable, # blocked, digits uncertain')
    board=np.where(grid,'+','#')
    board.flat[sites]=np.arange(8).astype(str)
    for row in board:
        print(''.join(row))
    print('pass probabilities',p.tolist())
    print('costs',c.tolist())
    print('tested',len(seq),'best priority',seq[totals.argmin()].tolist(),'cost',totals.min())
    print('adaptive cost',opt[0],'fixed cost',opt[1],'certificate',opt[3])
    t=tree(y,policy['adaptive'],8)
    def show(t,indent=''):
        if type(t)==int:
            print(indent,'escape' if t else 'enclosed')
            return
        print(indent,'query',t[0])
        show(t[1],indent+' B')
        show(t[2],indent+' P')
    show(t)


if __name__=='__main__':
    run()
