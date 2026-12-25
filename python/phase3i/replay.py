"""Repeat the simulation with a scalar, event-at-a-time verification engine."""
from unittest.mock import patch
import numpy as np
from .study import ROOT,CASES,simulate
from .online import confirm


def reference(claim,events,lookup,budget,block):
    feeds = {i:iter(events[lookup[i]]) for i in claim.sites}
    # Replicate the simulated decision even for the deliberately invalid bias case.
    return confirm(claim,lambda i:next(feeds[i]),budget,representative=True,block=block)


if __name__=='__main__':
    with np.load(ROOT/'records.npz') as data, patch('phase3i.study.sequential',reference):
        for case in CASES:
            size = len(data[case]) if case in CASES[:2] else 40
            np.testing.assert_array_equal(data[case][:size],simulate(case,size))
            print(case,size,'matched')
