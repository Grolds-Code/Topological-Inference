"""Exploratory check giving equal weight to each distinct clustered mask."""
import csv
from collections import defaultdict
import sys
from phase3n.study import load
from phase3q.study import scenarios
from .study import ROOT, save


def run(areas):
    with (ROOT/'cluster.csv').open() as f:
        ledger = {(r['county'],int(r['draw'])):r for r in csv.DictReader(f)}
    groups = defaultdict(list)
    for county,mode,draw,_,_,_,_,_,u,_ in scenarios(areas):
        if mode=='cluster' and (county,draw) in ledger:
            groups[county,u].append(ledger[county,draw])
    result = []
    for (county,_),rows in groups.items():
        triples = {tuple(int(r[k]) for k in ('ambiguous','greedy','pair')) for r in rows}
        assert len(triples)==1
        m,g,p = triples.pop()
        result.append([county,rows[0]['draw'],len(rows),m,g,p])
    save('distinct.csv','county first_draw repeats ambiguous greedy pair',result)
    print('distinct',len(result),'totals',*[sum(r[i] for r in result) for i in (3,4,5)])
    print('wins ties losses',*[sum((r[5]>r[4])-(r[5]<r[4])==j for r in result) for j in (1,0,-1)])


if __name__=='__main__':
    run(load(sys.argv[1] if len(sys.argv)>1 else None))
