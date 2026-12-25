"""Independent scalar reference for a single frozen claim, no outcome lookahead."""
from math import log, exp
from .policy import T


def confirm(claim,draw,budget,*,representative,block=1):
    """draw(site) supplies one fresh binary event. Never retry on the same data.

    The flag records an external sampling assumption. It cannot establish it.
    A block must be an independent group with the same expected mean.
    """
    if representative is not True:
        return -1,0
    if block not in (1,10) or not isinstance(budget,int) or budget<0:
        raise ValueError('invalid design')
    if not claim.sites or len(claim.sites)!=len(claim.high) or len(set(claim.sites))!=len(claim.sites):
        raise ValueError('invalid site list')
    used = 0
    for site,high in zip(claim.sites,claim.high):
        bets = (.45,.60) if high else (.10,.20)
        logs = [0.,0.]
        while True:
            if used+block>budget:
                return -1,used
            obs = [draw(site) for _ in range(block)]
            if any(x not in (0,1) for x in obs):
                raise ValueError('binary events required')
            used += block
            z = sum(obs)/block
            for i,q in enumerate(bets):
                logs[i] += log(q/T*z+(1-q)/(1-T)*(1-z))
            top = max(logs)
            if top+log(1+exp(min(logs)-top))>=log(40):
                break
    return int(claim.enclosed),used
