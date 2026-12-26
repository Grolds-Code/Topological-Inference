"""Road sensitivity and aggregate mainland comparison."""
import sys,json,csv,io,hashlib
from pathlib import Path
from urllib.request import urlopen
from collections import Counter
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra,connected_components
from .study import geometry,graph,load,source,norm,reachable

ROAD = 'https://raw.githubusercontent.com/KevKibush/kenya-roads-webmap/682b52a92d15f82e7c4824476d6736494d1224fc/Data/Road_Network.geojson'


def lines(path=None):
    raw = Path(path).read_bytes() if path else urlopen(ROAD,timeout=150).read()
    if hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()!='8d558c46de0cab19a75e710df92fa3aa9ddb88ed':
        raise ValueError('road source does not match pinned Git blob')
    for f in json.loads(raw)['features']:
        if f['properties']['CountyNa_1']=='Nairobi' and f['geometry']:
            yield f['properties']['Agg_Surf_T'],f['geometry']['coordinates']


def project(x):
    return (x-np.array([36.8,-1.3]))*np.deg2rad([np.cos(np.deg2rad(1.3)),1])*6371.0088


def streets(features):
    nodes,edges = {},{}
    counter = Counter()
    for surface,parts in features:
        counter[surface] += 1
        speed = {'Paved':30,'Unpaved':15}[surface]
        for line in parts:
            last = None
            for point in line:
                a = tuple(round(z,5) for z in point)
                i = nodes.setdefault(a,len(nodes))
                if last is not None and last!=i:
                    edge = min(i,last),max(i,last)
                    edges[edge] = max(speed,edges.get(edge,0))
                last = i
    pts = project(np.array(list(nodes)))
    a,b = np.array(list(edges)).T
    km = np.linalg.norm(pts[a]-pts[b],axis=1)
    def matrix(values):
        m = csr_matrix((values,(a,b)),shape=(len(pts),len(pts)))
        return m+m.T
    print('features vertices edges',sum(counter.values()),len(pts),len(edges))
    return pts,matrix(km),matrix(60*km/np.array(list(edges.values())))


def road_study(rows,features):
    coords = np.array([r[1] for r in rows])
    sites,km,minutes = streets(features)
    gap,nearest = cKDTree(sites).query(project(coords))
    total,component = connected_components(km,directed=False)
    print('components',total,'wards',len(rows))
    for threshold in (.5,1.,2.):
        valid = gap<=threshold
        counts = np.bincount(component[nearest[valid]],minlength=total)
        print('snap',threshold,'eligible largest component',valid.sum(),counts.max())
        if threshold==1:
            keep = valid&(component[nearest]==counts.argmax())
    if keep.sum()<7:
        print('too few connected wards')
        return
    x,d,rim = geometry(coords[keep])
    flags = np.array([r[2] for r in rows])[keep].T
    snap = nearest[keep]
    legs = gap[keep,None]+gap[None,keep]
    length = dijkstra(km,indices=snap)[:,snap]+legs
    t = dijkstra(minutes,indices=snap)[:,snap]
    times = t+legs*15
    slow = 2*t+legs*15
    ix = np.triu_indices(len(snap),1)
    print('pairs',len(ix[0]),'median direct km, model km, model minutes, slower minutes',
          *[round(np.median(z[ix]),3) for z in (d,length,times,slow)])
    eligible = flags.copy()
    eligible[:,list(rim)] = False
    for name,m in [('direct',d),('roads',length),('minutes',times),('slower',slow)]:
        np.fill_diagonal(m,0)
        adj = graph(x,m,3)
        y = reachable(adj,rim,flags)
        if name=='direct':
            base = y
        print(name,'queries connected changed',eligible.sum(),(y&eligible).sum(),
              ((base!=y)&eligible).sum())


def mainland(rows,table):
    flag = {name:int(fields[0]) for name,_,fields in rows}
    records = list(csv.DictReader(io.StringIO(table)))
    assert len({norm(r['shapeName']) for r in records})==len(records)
    matched = [r for r in records if norm(r['shapeName']) in flag]
    print('Siaya matched',len(matched),'of',len(records),'weighted percent',
          round(100*sum(float(r['ACC_5KM']) for r in matched)/sum(float(r['POP_sum']) for r in matched),3))
    for y in (0,1):
        a = [float(r['PCT_5KM']) for r in matched if flag[norm(r['shapeName'])]==y]
        print('whole day',y,'wards',len(a),'median percent',round(np.median(a),3) if a else 'NA')


def run(folder,features):
    areas = load(folder)
    mainland(areas['Siaya'],source('si',folder))
    road_study(areas['Nairobi'],features)


if __name__=='__main__':
    run(sys.argv[1] if len(sys.argv)>1 else None,lines(sys.argv[2] if len(sys.argv)>2 else None))
