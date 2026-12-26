"""Run with a directory containing n_master, n_ward and n_si, or fetch pinned files."""
import csv, hashlib, io, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.request import urlopen
import numpy as np
from scipy.spatial import ConvexHull
from phase3m.network import geometry, graph, flood

ROOT = Path(__file__).parent
FLAGS = ['Open_whole_day','Open_public_holidays','Open_weekends','Open_late_night']
RULES = (3,2,5,'D','radius')


def source(k,folder):
    m = json.loads((ROOT/'sources.json').read_text())[k]
    raw = ((Path(folder)/('n_'+k)).read_bytes() if folder else
           urlopen('https://raw.githubusercontent.com/{repo}/{ref}/{path}'.format(**m),timeout=90).read())
    if hashlib.sha256(raw).hexdigest()!=m['sha']:
        raise ValueError('source checksum mismatch '+k)
    return raw.decode('utf-8-sig')


def norm(t):
    return re.sub('[^a-z0-9]','',t.lower())


def load(folder=None):
    wards = json.loads(source('ward',folder))
    county = lambda w:w['ancestors'][0]['name']['en']
    key = lambda w:(norm(county(w)),norm(w['name']['en']))
    freq = Counter(map(key,wards))
    records = defaultdict(list)
    total = 0
    for row in csv.DictReader(io.StringIO(source('master',folder))):
        total += 1
        pair = norm(row['County']),norm(row['Ward'])
        if freq[pair]==1:
            records[pair].append(row)
    areas = defaultdict(list)
    for w in wards:
        items = records[key(w)]
        if items and any(w["geo"][z] is None for z in ("lon","lat")):
            print("Missing coordinates",county(w),key(w)[1])
            continue
        if not items:
            continue
        fields = [{r[f] for r in items} for f in FLAGS]
        if all('Yes' in t or t=={'No'} for t in fields):
            areas[county(w)].append((key(w)[1],[float(w['geo'][z]) for z in ('lon','lat')],
                                     ['Yes' in t for t in fields]))
    print('register matched total',sum(map(len,records.values())),total,
          'ward coverage',sum(map(len,areas.values())),len(wards),'counties',len(areas))
    return areas


def reachable(adj,rim,flags):
    out = np.zeros_like(flags,bool)
    for j,f in enumerate(flags):
        out[j,list(flood(adj,rim,f))] = True
    return out


def moran(adj,flag,rng):
    if np.ptp(flag.astype(int))==0:
        return 'NA','NA'
    z = flag.astype(float)-flag.mean()
    mat = np.zeros((len(z),len(z)))
    for i,neighbours in enumerate(adj):
        mat[i,list(neighbours)] = 1
    zz = np.array([z]+[rng.permutation(z) for _ in range(999)])
    stats = np.einsum('ij,ij->i',zz@mat,zz)*len(z)/(mat.sum()*(z@z))
    return round(stats[0],6),round((1+(stats[1:]>=stats[0]-1e-12).sum())/1000,3)


def masked(adj,rim,flags,keep):
    lo = reachable(adj,rim,flags & keep)
    hi = reachable(adj,rim,flags | ~keep)
    return lo[:,keep],hi[:,keep]


def tally(adj,rim,flags,keep,rebuilt,newrim,limits=None):
    oldrim = set(np.flatnonzero(np.isin(np.flatnonzero(keep),list(rim))))
    y = flags[:,keep]
    eligible = y.copy()
    eligible[:,list(oldrim|newrim)] = False
    lo,hi = limits if limits is not None else masked(adj,rim,flags,keep)
    fresh = reachable(rebuilt,oldrim,y)
    both = reachable(rebuilt,newrim,y)
    return np.stack([eligible,eligible&~hi,eligible&~hi&fresh,eligible&~hi&both,
                     eligible&lo,eligible&lo&~fresh,eligible&lo&~both],axis=1).sum(2)


def evaluate(areas,reps=100):
    rng = np.random.default_rng(1372101)
    perm = np.random.default_rng(1372102)
    out,stats = [],[]
    for county,rows in sorted(areas.items()):
        n = len(rows)
        coords = np.array([r[1] for r in rows])
        flags = np.array([r[2] for r in rows]).T
        if n<8 or np.linalg.matrix_rank(coords-coords.mean(0))<2:
            print('excluded',county,n)
            continue
        x,d,rim = geometry(coords)
        radius = np.median(np.sort(d,axis=1)[:,3])
        def make(x,d,k):
            if k=='radius':
                return tuple(tuple(np.flatnonzero((a>0)&(a<=radius))) for a in d)
            return graph(x,d,k)
        adj = {k:make(x,d,k) for k in RULES}
        stats.append([county,n,*moran(adj[3],flags[0],perm)])
        size = min(int(n*.30),n-6)
        for mode in ['random','cluster']:
            counts = {k:np.zeros((4,7),int) for k in RULES}
            hits = Counter()
            for _ in range(reps):
                removed = (rng.choice(n,size,replace=False) if mode=='random' else
                           np.argsort(d[rng.integers(n)],kind='stable')[:size])
                keep = np.ones(n,bool)
                keep[removed] = False
                xx,dd = x[keep],d[keep][:,keep]
                newrim = set(ConvexHull(xx).vertices)
                for k in RULES:
                    delta = tally(adj[k],rim,flags,keep,make(xx,dd,k),newrim)
                    counts[k] += delta
                    hits[k] += int(delta[:,2].sum()>0)
                    if k=='radius':
                        assert not delta[:,[2,5]].any()
            for k in RULES:
                for name,row in zip(FLAGS+['all'],[*counts[k],counts[k].sum(0)]):
                    out.append([county,mode,str(k),name,*row,hits[k] if name=='all' else ''])
    return out,stats


def summarize(rows,stats):
    for mode in ('random','cluster'):
        for k in RULES:
            a = np.array([r[4:] for r in rows if r[1:4]==[mode,str(k),'all']])
            print(mode,k,'counties tested/eligible/reversed',len(a),(a[:,1]>0).sum(),
                  (a[:,2]>0).sum(),'totals',*a.sum(0))
    ps = [r[-1] for r in stats if r[-1]!='NA']
    print('Moran tests, p<=.05, Bonferroni',len(ps),sum(p<=.05 for p in ps),
          sum(p<=.05/len(ps) for p in ps))


def save(name,header,rows):
    with (ROOT/name).open('w',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows([header.split(),*rows])


if __name__=='__main__':
    rows,stats = evaluate(load(sys.argv[1] if len(sys.argv)>1 else None))
    summarize(rows,stats)
    save('counts.csv','county mask rule schedule queries certainly_separate new_link_reversals rebuilt_rim_reversals certainly_connected lost_fixed_rim lost_rebuilt_rim masks_with_reversals',rows)
    save('moran.csv','county matched_wards whole_day_I permutation_p',stats)
