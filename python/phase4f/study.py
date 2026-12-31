"""Five-reading, same-field adversarial replays."""
import csv
import gzip
import io
from pathlib import Path
import sys
from phase3q.policies import singles
from phase4e.study import fields
from .robust import Certificates, idx

ROOT = Path(__file__).parent
MODES = ('labels','local','any')


def choose(z, p, u):
    if not u:
        return z.d & -z.d
    def rank(v):
        # Equal-weight gain, omitting a term constant across candidates.
        return (z.exact(p | v).bit_count()-z.exact(p | (u ^ v)).bit_count(),
                z.g[idx(v)].bit_count(), -v)
    return max(singles(u),key=rank)


def policy(z, strategy, read):
    if strategy not in ('breadth','confirm') or not z.d:
        raise ValueError('require a strategy and a hidden site')
    history = []
    p, u = z.p, z.d
    spent = False

    def ask(v):
        answer = read(v,len(history)+1)
        history.append((v,answer))
        return answer

    while len(history)<5:
        v = choose(z,p,u)
        bit = ask(v)
        if strategy=='confirm' and not spent and len(history)<5:
            if ask(v)!=bit:
                spent = True
                if len(history)<5:
                    bit = ask(v)
                else:
                    break
        if v & u:
            u ^= v
            if bit:
                p |= v
    return history


def wrong(lo, hi, truth):
    return ((lo & ~truth) | (truth & ~hi)).bit_count()


def evaluate(z, truth, strategy, error, initial):
    bad = {1,2} if error=='double' else {error}
    history = policy(z,strategy,lambda v,i: int(bool(v & truth) ^ (i in bad)))
    actual = z.exact(truth)
    first = dict(reversed(history))
    lo = z.p | sum(v for v,b in first.items() if b)
    hi = lo | (z.d & ~sum(first))
    naive = z.exact(lo),z.exact(hi)
    row = [strategy,error,initial.bit_count(),len(first),
           ' '.join(f'{idx(v)}={b}' for v,b in history),
           (initial & ~(naive[0]^naive[1])).bit_count(),wrong(*naive,actual)]
    for mode in MODES:
        last = z.bounds([],mode)
        for end in range(1,6):
            cur = z.bounds(history[:end],mode)
            if last[0] & ~cur[0] or cur[1] & ~last[1] or cur[0] & ~cur[1]:
                raise AssertionError(('nesting',mode,history))
            if error!='double' and wrong(*cur,actual):
                raise AssertionError(('false claim',mode,history))
            last = cur
        yes, possible = last
        row.extend([(initial & ~(yes^possible)).bit_count(),wrong(yes,possible,actual),
                    hex(yes),hex(z.q & ~possible)])
    return row


def main(folder):
    cases = fields(folder)
    if len(cases)!=643:
        raise ValueError('cohort changed')
    header = 'region area mask draw label hidden strategy error initial distinct reports naive naive_wrong'.split()
    for mode in MODES:
        header.extend([mode,mode+'_wrong',mode+'_yes',mode+'_no'])
    with (ROOT/'histories.csv.gz').open('wb') as output, gzip.GzipFile(
            fileobj=output,mode='wb',filename='',mtime=0) as stream, io.TextIOWrapper(
                stream,encoding='utf8',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(header)
        for key,g,t,p,u,q,y,_ in cases:
            z = Certificates(g,t,p,u,q)
            initial = z.exact(p|u) ^ z.exact(p)
            if not initial:
                raise ValueError('no ambiguity')
            for strategy in ('breadth','confirm'):
                for error in range(6):
                    w.writerow([*key,*evaluate(z,y,strategy,error,initial)])
            w.writerow([*key,*evaluate(z,y,'confirm','double',initial)])
    print('fields',len(cases))


if __name__=='__main__':
    main(sys.argv[1] if len(sys.argv)>1 else None)
