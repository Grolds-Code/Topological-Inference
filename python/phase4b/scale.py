"""Independent network topology stress tests. All binary labels are simulated."""
import hashlib
from pathlib import Path
import sys
from time import perf_counter
from urllib.request import urlopen
import numpy as np
from phase3q.policies import bits
from .boundary import encode,inspect
from .geography import save

REF = 'd1639b4ef218c17928ba573e806ddf8ba5e7ae6d'
SOURCES = {
    'Anaheim':(416,914,'99933b415e9500b13907829c37a43cfa9141714fad5af279081e28e5f9356f9a'),
    'SiouxFalls':(24,76,'ace99b24cec69c273ff0cf3d6d074110177f0cc0ae24b0c7a9f4f4cb5e27635c')}


def network(name,folder=None):
    n,arcs,digest = SOURCES[name]
    url = f'https://raw.githubusercontent.com/bstabler/TransportationNetworks/{REF}/{name}/{name}_net.tntp'
    raw = (Path(folder)/name).read_bytes() if folder else urlopen(url,timeout=90).read()
    if hashlib.sha256(raw).hexdigest()!=digest:
        raise ValueError('source checksum mismatch')
    adj = [set() for _ in range(n)]
    count = 0
    for line in raw.decode().splitlines():
        if line.strip() and line.strip()[0].isdigit():
            a,b = (int(x)-1 for x in line.split()[:2])
            adj[a].add(b)
            adj[b].add(a)
            count += 1
    assert count==arcs
    return encode(adj)


def grid(side):
    adj = []
    targets = []
    for i in range(side**2):
        x,y = divmod(i,side)
        if min(x,y)==0 or max(x,y)==side-1:
            targets.append(i)
        adj.append([a*side+b for a,b in ((x+1,y),(x,y+1),(x-1,y),(x,y-1))
                    if 0<=a<side and 0<=b<side])
    return encode(adj),bits(targets)


def simulate(name,g,sets,rate,rng):
    n = len(g)
    stats = np.zeros((len(sets),4),int)
    times = [[] for _ in sets]
    for _ in range(100):
        hidden = bits(rng.choice(n,int(n*rate),replace=False))
        p = bits(np.flatnonzero(rng.random(n)<.5)) & ~hidden
        for i,target in enumerate(sets):
            start = perf_counter()
            a,c,w,_ = inspect(g,target,p,hidden,p & ~target)
            times[i].append(1000*(perf_counter()-start))
            stats[i] += [int(a>0),int(w is not None),a,c]
    for i,target in enumerate(sets):
        yield [name,n,rate,target.bit_count(),*stats[i],round(float(np.median(times[i])),4)]


def run(folder):
    rng = np.random.default_rng(40117)
    rows = []
    for name in SOURCES:
        g = network(name,folder)
        order = sorted(range(len(g)),key=lambda i:(-g[i].bit_count(),i))
        sets = [bits(order[:k]) for k in (1,4)]
        rows.extend(simulate(name,g,sets,.3,rng))
    for side in (6,10,16,24):
        g,t = grid(side)
        for rate in (.1,.3,.5):
            rows.extend(simulate('grid',g,[t],rate,rng))
    save('scale.csv','graph nodes hidden_rate targets ambiguous_fields structural_fields ambiguous_starts components median_ms',rows)


if __name__=='__main__':
    run(sys.argv[1] if len(sys.argv)>1 else None)
