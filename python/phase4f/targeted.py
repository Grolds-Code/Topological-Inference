"""Post hoc policy. Rank sites by gain that survives one local edge edit."""
import csv
import gzip
from statistics import mean
import sys
from phase3q.policies import singles
from phase4e.study import fields
from .study import ROOT, Certificates, idx, choose, wrong
from .summarize import save


def pick(z,p,u,initial):
    def score(v):
        lo = z.lower(p | v) & initial
        hi = z.upper(p | (u ^ v),False) & initial
        nominal = z.exact(p | v).bit_count() - z.exact(p | (u ^ v)).bit_count()
        return (lo.bit_count()-hi.bit_count(),nominal,z.g[idx(v)].bit_count(),-v)
    return max(singles(u), key=score)


def simulate(z,y,initial,rule):
    p,u = z.p,z.d
    order = []
    for _ in range(2):
        v = pick(z,p,u,initial) if rule=='local' else choose(z,p,u)
        order.append(idx(v))
        p |= y & v
        u &= ~v
    lo,hi = z.lower(p),z.upper(p|u,False)
    if wrong(lo,hi,z.exact(y)):
        raise AssertionError('incorrect')
    return (initial & ~(lo^hi)).bit_count(), '-'.join(map(str,order))


def main(folder):
    with gzip.open(ROOT/'histories.csv.gz','rt') as f:
        clean = [r for r in csv.DictReader(f) if r['strategy']=='confirm' and r['error']=='0']
    rows = []
    for r,(key,g,t,p,u,q,y,_) in zip(clean,fields(folder),strict=True):
        z = Certificates(g,t,p,u,q)
        initial = z.exact(p|u)^z.exact(p)
        before,path = simulate(z,y,initial,'nominal')
        after,new = simulate(z,y,initial,'local')
        if (before!=int(r['local']) or path!='-'.join(a.split('=')[0]
                for a in r['reports'].split()[:4:2])):
            raise AssertionError(key)
        rows.append([*key,initial.bit_count(),before,after,path,new])
    save('targeted.csv','region area mask draw label hidden initial nominal local path_nominal path_local',rows)
    for region in ('Kenya','NC'):
        d = [r[6:9] for r in rows if r[0]==region]
        print(region,mean(b/n for n,a,b in d),sum(b>a for n,a,b in d),
              sum(b==a for n,a,b in d),sum(b<a for n,a,b in d))


if __name__=='__main__':
    main(sys.argv[1] if len(sys.argv)>1 else None)
