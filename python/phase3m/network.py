"""Connectivity queries on irregular graphs. Unknown=-1, NO=0, YES=1."""
from heapq import heappop,heappush
import numpy as np
from scipy.spatial import ConvexHull,Delaunay
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_flow,minimum_spanning_tree


def geometry(coords):
    lon,lat = np.radians(coords).T
    x = np.column_stack(((lon-lon.mean())*np.cos(lat.mean()),lat-lat.mean()))
    a = (np.sin((lat[:,None]-lat)/2)**2 +
         np.outer(np.cos(lat),np.cos(lat))*np.sin((lon[:,None]-lon)/2)**2)
    dist = 2*6371.0088*np.arcsin(np.sqrt(np.clip(a,0,1)))
    return x,dist,set(map(int,ConvexHull(x).vertices))


def graph(x,dist,k):
    n = len(x)
    adj = np.zeros((n,n),bool)
    if k=='D':
        for tri in Delaunay(x).simplices:
            adj[np.ix_(tri,tri)] = True
    else:
        for i in range(n):
            adj[i,np.argsort(dist[i],kind='stable')[1:k+1]] = True
        adj |= minimum_spanning_tree(dist).toarray()>0
    np.fill_diagonal(adj,False)
    return tuple(tuple(map(int,np.flatnonzero(row))) for row in adj|adj.T)


def flood(adj,rim,allowed):
    """Reference by reverse flood from passable rim vertices."""
    reached = {i for i in rim if allowed[i]}
    stack = list(reached)
    while stack:
        i = stack.pop()
        for j in adj[i]:
            if allowed[j] and j not in reached:
                reached.add(j)
                stack.append(j)
    return reached


def shortest(adj,rim,s,state,weights):
    queue = [(0.,0,s,(s,))]
    done = set()
    while queue:
        cost,hops,i,path = heappop(queue)
        if i in done:
            continue
        done.add(i)
        if i in rim:
            return path
        for j in adj[i]:
            if state[j]!=0 and j not in done:
                heappush(queue,(cost+(weights[j] if state[j]<0 else 0.),hops+1,j,path+(j,)))
    return None


def cut_size(adj,rim,s,state):
    n = len(adj)
    capacity = np.zeros((2*n+1,2*n+1),dtype=np.int32)
    for i,neighbours in enumerate(adj):
        if state[i]==0:
            continue
        capacity[2*i,2*i+1] = 1 if state[i]<0 else n+1
        for j in neighbours:
            capacity[2*i+1,2*j] = n+1
        if i in rim:
            capacity[2*i+1,2*n] = n+1
    return maximum_flow(csr_matrix(capacity),2*s,2*n).flow_value


def query(adj,rim,s,roundtrip,observe,policy,limit=8,km=np.inf):
    """Query only through a callback. Source is known YES and free."""
    if policy not in ('nearest','fewest','distance') or s in rim:
        raise ValueError('invalid policy or source')
    state = np.full(len(adj),-1,dtype=int)
    state[s] = 1
    cost = 0.
    weights = roundtrip if policy=='distance' else np.ones(len(adj))
    for used in range(limit+1):
        path = shortest(adj,rim,s,state,weights)
        if path is None:
            return 0,used,cost
        unknown = [j for j in path if state[j]<0]
        if not unknown:
            return 1,used,cost
        if used==limit:
            break
        if policy=='nearest':
            j = min(np.flatnonzero(state<0),key=lambda j:(roundtrip[j],j))
        else:
            j = unknown[0]
        if cost+roundtrip[j]>km:
            break
        val = observe(j)
        if val not in (0,1):
            raise ValueError('observation must be binary')
        state[j] = val
        cost += roundtrip[j]
    return -1,used,cost
