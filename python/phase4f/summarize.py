"""Field-weighted summaries. Minimise before averaging across fields."""
from collections import defaultdict
from statistics import mean
import csv
import gzip
from .study import ROOT, MODES


def save(name, header, rows):
    with (ROOT/name).open('w',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)


def main():
    groups = defaultdict(dict)
    with gzip.open(ROOT/'histories.csv.gz','rt') as stream:
        for r in csv.DictReader(stream):
            key = r['region'],r['area'],r['label'],r['hidden']
            scenario = r['strategy'],r['error']
            if scenario in groups[key]:
                raise ValueError('duplicate')
            groups[key][scenario] = r
    summary, paired, errors = [], [], []
    for region,n in [('Kenya',575),('NC',68)]:
        data = [v for k,v in groups.items() if k[0]==region]
        if len(data)!=n or any(len(v)!=13 for v in data):
            raise ValueError('wrong cohort')
        for mode in MODES:
            scores = {}
            for policy in ('breadth','confirm'):
                def fractions(v):
                    return [int(v[policy,str(i)][mode])/int(v[policy,str(i)]['initial'])
                            for i in range(6)]
                f = list(map(fractions,data))
                minima = [min(a) for a in f]
                scores[policy] = minima
                summary.append([region,mode,policy,n,round(mean(minima),8),
                                round(mean(a[0] for a in f),8),sum(x>0 for x in minima),
                                sum(x==1 for x in minima)])
            delta = [a-b for a,b in zip(scores['confirm'],scores['breadth'])]
            paired.append([region,mode,sum(x>0 for x in delta),sum(x==0 for x in delta),
                           sum(x<0 for x in delta),round(mean(delta),8)])
        for policy,scenario,indices in [('breadth','single','12345'),('confirm','single','12345'),
                                        ('confirm','double',['double'])]:
            rows = [v[policy,i] for v in data for i in indices]
            for mode in ('naive',*MODES):
                bad = [int(row[mode+'_wrong']) for row in rows]
                errors.append([region,policy,scenario,mode,len(rows),sum(x>0 for x in bad),sum(bad)])
    save('coverage.csv','region model strategy fields mean_minimum mean_clean some_in_all all_in_all',summary)
    save('paired.csv','region model better equal worse mean_difference',paired)
    save('errors.csv','region strategy scenario model histories histories_wrong wrong_answers',errors)


if __name__=='__main__':
    main()
