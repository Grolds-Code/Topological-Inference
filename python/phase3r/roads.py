"""Nairobi sensitivity using the pinned Phase 3N road source."""
import sys
import json
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import dijkstra,connected_components
from phase3n.transport import streets, lines, project
from phase3n.study import load, geometry
from phase3q.study import scenarios
from .design import compare_cost
from .study import cost_table


def matrices(rows,features):
    coords = np.array([r[1] for r in rows])
    sites,km,minutes = streets(features)
    gap,nearest = cKDTree(sites).query(project(coords))
    _,component = connected_components(km,directed=False)
    valid = gap<=1
    largest = np.bincount(component[nearest[valid]]).argmax()
    use = valid & (component[nearest]==largest)
    snap = nearest[use]
    assert len(snap)==79
    direct = geometry(coords[use])[1]
    legs = gap[use,None]+gap[None,use]
    road = dijkstra(km,indices=snap)[:,snap]
    drive = dijkstra(minutes,indices=snap)[:,snap]
    models = {'direct':direct*2,'minutes':drive+legs*15,'slow':2*drive+legs*15}
    ix = np.triu_indices(len(snap),1)
    stats = [round(float(np.median(m[ix])),3) for m in (direct,road+legs,models['minutes'],models['slow'])]
    print('distance and time medians',stats)
    assert stats==[8.706,11.574,26.573,51.004]
    return [r for r,ok in zip(rows,use) if ok],models


def run(rows,features):
    sample,models = matrices(rows,features)
    out = {}
    for county,mode,draw,d,keep,f,degree,states,u,truth in scenarios({'Nairobi':sample}):
        def observe(x):
            return [bool(y&x) for y in truth]
        for name,t in models.items():
            for rule,vals in compare_cost(f,states,u,degree,observe,d,t,keep):
                out.setdefault((county,mode,name,rule),np.zeros(6))[:] += vals
    cost_table('nairobi.csv',out)
    for name in models:
        for rule in ('gain','ratio','weighted'):
            print(name,rule,sum(v for k,v in out.items() if k[2:]==(name,rule)))


if __name__=='__main__':
    run(load(sys.argv[1] if len(sys.argv)>1 else None)['Nairobi'],
        lines(sys.argv[2] if len(sys.argv)>2 else None))
