"""Replay via incremental wealth and an event-at-a-time cursor."""
from collections import defaultdict
from unittest.mock import patch
import numpy as np
from .study import ROOT,CASES,simulate,plan


def scalar(grid,claim,draws,k,adaptive=False,budget=750):
    pos = defaultdict(int)
    work = grid.copy()
    possible = int(claim is not None and len(claim.sites)<=k)
    count = 0
    trials = 0
    def result(d):
        return d,len(pos),count,possible,trials
    for attempt in range(3 if adaptive else 1):
        if claim is None or len(set(pos)|set(claim.sites))>k or count==budget:
            return result(-1)
        trials += 1
        rejected = False
        for site,high in zip(claim.sites,claim.high):
            wealth = [1.,1.,1.,1.]
            while count<budget:
                event = draws[site,pos[site]]
                pos[site] += 1
                count += 1
                for j,q in enumerate((.10,.20,.45,.60)):
                    wealth[j] *= q/.30 if event else (1-q)/.70
                low,above = sum(wealth[:2])/2,sum(wealth[2:])/2
                accept,oppose = (above,low) if high else (low,above)
                if accept>=(60 if adaptive else 20):
                    break
                if adaptive and oppose>=6:
                    work.flat[site] = not high
                    rejected = True
                    break
            else:
                return result(-1)
            if rejected:
                break
        if not rejected:
            return result(int(claim.enclosed))
        claim = plan(work)
    return result(-1)


if __name__=='__main__':
    with np.load(ROOT/'records.npz') as records,patch('phase3k.study.verify',scalar):
        for case in CASES:
            for key,a in simulate(case,50).items():
                np.testing.assert_array_equal(records[key][:len(a)],a)
                print(key,len(a),'matched')
