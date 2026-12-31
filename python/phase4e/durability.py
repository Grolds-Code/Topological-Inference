"""Exploratory post-stop certificates. Unknown is an explicit outcome."""
import gzip
from itertools import product
from collections import Counter
from phase4b.boundary import grow
from phase3q.policies import singles
import csv
import sys
from .study import ROOT, fields, sufficient


def certify(g,t,p,u,q,limit=6):
    guaranteed = grow(g,t,p)[0]
    possible = grow(g,t,p|u)[0]
    remaining = possible & ~guaranteed
    unresolved = False
    while remaining:
        block = grow(g,remaining & -remaining,remaining)[0]
        remaining ^= block
        queries, hidden = q & block, u & block
        groups = 0
        left = queries
        while left:
            groups += 1
            left &= ~grow(g,left & -left,p)[0]
        if groups <= 2 or hidden.bit_count() <= 1:
            continue
        if hidden.bit_count() > limit:
            unresolved = True
            continue
        sites = list(singles(hidden))
        for state in product((0,1,2),repeat=len(sites)):
            if state.count(0)<2:
                continue
            opened = sum(x for x,i in zip(sites,state) if i==1)
            unknown = sum(x for x,i in zip(sites,state) if i==0)
            if not sufficient(g,t,p|opened,unknown,queries):
                return 'fails'
    return 'unresolved' if unresolved else 'certified'


def main(folder):
    with gzip.open(ROOT/'replay.csv.gz','rt') as f:
        rows = [r for r in csv.DictReader(f) if r['stage']=='unit' and r['rule']=='pair']
    out = []
    for r,(key,g,t,p,u,q,y,_) in zip(rows,fields(folder),strict=True):
        if tuple(map(str,key))!=tuple(r[k] for k in 'region area mask draw label hidden'.split()):
            raise ValueError('field mismatch')
        if r['true']=='0':
            continue
        visited = sum(1<<int(i) for i in r['path'].split('-'))
        answer = 'one_step_failure' if int(r['lost']) else certify(g,t,p|(visited&y),u^visited,q)
        # Additional diagnostic only. These outcomes are never used for selection.
        left = u ^ visited
        known = p | (visited & y)
        lost = [i.bit_length()-1 for i in singles(left)
                if not sufficient(g,t,known | (i & y),left ^ i,q)]
        if lost and answer != 'one_step_failure':
            raise AssertionError(key)
        out.append([*key,answer,len(lost),left.bit_count()])
    print(Counter((r[0],r[6]) for r in out))
    with (ROOT/'durability.csv').open('w',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow('region area mask draw label hidden outcome actual_losses remaining'.split())
        w.writerows(out)


if __name__=='__main__':
    main(sys.argv[1] if len(sys.argv)>1 else None)
