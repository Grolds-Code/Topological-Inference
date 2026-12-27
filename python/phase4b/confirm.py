"""Secondary check of North Carolina exceptions with a flow formulation."""
import sys
import numpy as np
from phase3n.study import geometry, graph
from phase3m.network import flood
from phase3q.study import scenarios
from phase3r.transfer import counties
from phase4a.audit import ids, classify
from phase4a.flow import distance
from .geography import save


def run(folder):
    rows = counties(folder)
    x,d,t = geometry(np.array([r[1] for r in rows]))
    adj = graph(x,d,3)
    result = []
    for _,mode,draw,_,keep,_,_,states,u,_ in scenarios({'NC':rows}):
        retained = np.flatnonzero(keep).tolist()
        sub = graph(x[keep],d[keep][:,keep],3)
        rim = {i for i,v in enumerate(retained) if v in t}
        for flag,(p,q) in zip(('BIR74','BIR79'),states):
            live,hidden,queries = ids(p),ids(u),ids(q)
            raw = {retained[i] for i in flood(sub,rim,[v in live for v in retained])}
            def reach(opened):
                return flood(adj,t,[v in opened for v in range(len(rows))])
            yes = (reach(live) | (raw & reach(live|hidden))) & queries
            no = queries-yes
            args = adj,t,live,hidden
            kind,s,neg,_ = classify(*args,yes,no)
            if kind!='higher':
                continue
            edits = distance(*args,yes,no)
            assert edits>0
            assert distance(*args,yes,set())==distance(*args,set(),no)==0
            assert all(distance(*args,yes,{v})==0 for v in no)
            assert distance(*args,{s},set(neg))>0
            assert all(distance(*args,{s},set(neg)-{v})==0 for v in neg)
            result.append([mode,draw,flag,len(queries),s,' '.join(map(str,neg)),edits])
    print(result)
    save('confirmed.csv','mode draw flag queries yes no joint_edits',result)


if __name__=='__main__':
    run(sys.argv[1] if len(sys.argv)>1 else None)
