"""Exploratory graph-only uncertainty ceiling after exact label revelation."""
import csv
import gzip
import sys
from statistics import mean
from phase4e.study import fields
from .study import ROOT, Certificates
from .summarize import save


def main(folder):
    with gzip.open(ROOT/'histories.csv.gz','rt') as f:
        clean = [r for r in csv.DictReader(f) if r['strategy']=='confirm' and r['error']=='0']
    rows = []
    for r,(key,g,t,p,u,q,y,_) in zip(clean,fields(folder),strict=True):
        if tuple(r[k] for k in 'region area mask draw label hidden'.split())!=tuple(map(str,key)):
            raise ValueError('mismatched field')
        z = Certificates(g,t,p,u,q)
        initial = z.exact(p|u) ^ z.exact(p)
        true = z.exact(y)
        deletion = (true ^ z.lower(y)) & initial
        addition = (z.upper(y,False) ^ true) & initial
        any_addition = (z.upper(y,True) ^ true) & initial
        if (deletion & addition or addition & ~any_addition or
                (int(r['local_yes'],16) & ~z.lower(y)) or
                (int(r['local_no'],16) & z.upper(y,False))):
            raise AssertionError(key)
        rows.append([*key,initial.bit_count(),(true & initial).bit_count(),
                     deletion.bit_count(),addition.bit_count(),any_addition.bit_count()])
    save('ceiling.csv','region area mask draw label hidden initial yes deletion_loss local_add_loss any_add_loss',rows)
    for region in ('Kenya','NC'):
        a = [r[-5:] for r in rows if r[0]==region]
        print(region,'total, yes, deletion, local addition, any addition',list(map(sum,zip(*a))))
        print('mean fractions yes / deletion / local addition / any addition',
              [mean(r[j]/r[0] for r in a) for j in range(1,5)])
        print('zero local coverage',sum(n==d+b for n,y,d,b,c in a))


if __name__=='__main__':
    main(sys.argv[1] if len(sys.argv)>1 else None)
