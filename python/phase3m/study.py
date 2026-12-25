"""python -m phase3m.study [path to pinned GeoJSON]. No row-level output."""
import hashlib
import json
import sys
from pathlib import Path
from urllib.request import urlopen
from collections import Counter
import numpy as np
from .network import geometry,graph,flood,shortest,cut_size,query

URL = ('https://raw.githubusercontent.com/urbanbigdatacentre/ideamaps-models/'
       '4e97ed21064081c33bf255de8f958c4cf91e9e51/models/general-healthcare-access-deprivation/'
       'scripts/Kisumu/data-inputs/healthcare_facilities.geojson')
DIGEST = 'e57dc212473a507b01a876a8ce5414ee906dacf74594a969efc8cccf245a82a9'
POLICIES = ('nearest','fewest','distance')
GRAPHS = (3,2,5,'D')


def load(path=None):
    raw = Path(path).read_bytes() if path else urlopen(URL,timeout=45).read()
    if hashlib.sha256(raw).hexdigest()!=DIGEST:
        raise ValueError('source differs from frozen version')
    features = json.loads(raw)['features']
    props = [f['properties'] for f in features]
    coords = np.array([f['geometry']['coordinates'] for f in features])
    keys = list(props[0])
    keys = keys[keys.index('Accidents and Emergency Casualty Services'):]
    mapping = {'YES':1,'NO':0,'N/A':-1}
    data = np.array([[mapping[p[k]] for p in props] for k in keys])
    assert len(np.unique(coords,axis=0))==len(coords)
    assert all(f['geometry']['type']=='Point' for f in features)
    groups = np.array([p['Sub_Couinty'] for p in props])
    return coords,data,groups


def tasks(data,rim):
    return [(j,i) for j,y in enumerate(data) for i in range(len(y)) if i not in rim and y[i]==1]


def labels(adj,rim,data,pairs):
    out = []
    for j,s in pairs:
        lo = s in flood(adj,rim,data[j]==1)
        hi = s in flood(adj,rim,data[j]!=0)
        out.append(int(lo) if lo==hi else -1)
    return np.array(out)


def summary(y):
    return tuple(int((y==t).sum()) for t in [1,0,-1])


def analyse(coords,data,groups):
    keep = (data>=0).all(0)
    assert (data[:,~keep]==-1).all()
    print('rows, fields, complete rows',len(coords),len(data),keep.sum())
    for name in sorted(set(groups)):
        mask = groups==name
        print(name,'unrecorded/total',sum(mask&~keep),sum(mask))
    print('complete nonconstant fields',sum((data>=0).all(1)&(np.ptp(data,axis=1)>0)))
    x,dist,rim = geometry(coords)
    pairs = tasks(data,rim)
    print('full hull, fields contributing, queries',len(rim),len(set(j for j,s in pairs)),len(pairs))
    for k in GRAPHS:
        adj = graph(x,dist,k)
        y = labels(adj,rim,data,pairs)
        if k==3:
            base = y
            full = dict(zip(pairs,y))
            need_yes,need_no = [],[]
            for (j,s),d in zip(pairs,y):
                if d<0:
                    path = shortest(adj,rim,s,data[j],np.ones(len(coords)))
                    need_yes.append(sum(data[j,i]<0 for i in path))
                    need_no.append(cut_size(adj,rim,s,data[j]))
            for name,values in [('yes',need_yes),('no',need_no)]:
                print('minimum unknown',name,'histogram',sorted(Counter(map(int,values)).items()))
        print('full graph',k,'edges',sum(map(len,adj))//2,'connected separated unresolved',*summary(y),
              'changed vs k3',(y!=base).sum())
    ids = np.flatnonzero(keep)
    data = data[:,keep]
    fields = np.flatnonzero(np.ptp(data,axis=1)>0)
    data = data[fields]
    x,dist,rim = geometry(coords[keep])
    pairs = tasks(data,rim)
    print('restricted hull, nonconstant fields, contributing, queries',len(rim),len(fields),
          len(set(j for j,s in pairs)),len(pairs))
    for k in GRAPHS:
        adj = graph(x,dist,k)
        y = labels(adj,rim,data,pairs)
        if k==3:
            ref = y
            shared = [(full[fields[j],ids[s]],d) for (j,s),d in zip(pairs,y) if (fields[j],ids[s]) in full]
            print('shared (full,restricted) counts',sorted(Counter((int(a),int(b)) for a,b in shared).items()))
        print('restricted graph',k,'edges',sum(map(len,adj))//2,'connected separated unresolved',
              *summary(y),'changed vs k3',(y!=ref).sum())
        for limit,km in [(2,np.inf),(4,np.inf),(8,np.inf),(8,20)]:
            for policy in POLICIES:
                rows = [query(adj,rim,s,2*dist[s],data[j].__getitem__,policy,limit,km) for j,s in pairs]
                d,u,c = np.array(rows).T
                assert (u<=limit).all() and (c<=km).all()
                print(k,limit,km,policy,'TP TN wrong abstain checks km',
                      ((d==1)&(y==1)).sum(),((d==0)&(y==0)).sum(),((d>=0)&(d!=y)).sum(),
                      (d<0).sum(),round(u.mean(),3),round(c.mean(),3))
                assert ((d==-1)|(d==y)).all()
                if limit==8 and km==20 and policy=='fewest':
                    few = d
                if limit==8 and km==20 and policy=='distance':
                    print('distance wins losses',((d==y)&(few!=y)).sum(),((few==y)&(d!=y)).sum())
    g = np.random.default_rng(1371101)
    adj = graph(x,dist,3)
    for prob in (.05,.20):
        outcomes = []
        for (j,s),old in zip(pairs,ref):
            for _ in range(20):
                changed = np.logical_xor(data[j],g.random(len(x))<prob).astype(int)
                changed[s] = 1
                y = int(s in flood(adj,rim,changed==1))
                row = [y,old]
                for policy in POLICIES[1:]:
                    d,_,_ = query(adj,rim,s,2*dist[s],changed.__getitem__,policy,8,20)
                    row.append(d)
                outcomes.append(row)
        y,old,few,weighted = np.array(outcomes).T
        print('synthetic',prob,'trials',len(y),'stale errors',(old!=y).sum())
        for name,d in [('fewest',few),('distance',weighted)]:
            print(name,'correct wrong abstain',(d==y).sum(),((d>=0)&(d!=y)).sum(),(d<0).sum())
            assert ((d==-1)|(d==y)).all()


if __name__=='__main__':
    analyse(*load(sys.argv[1] if len(sys.argv)>1 else None))
