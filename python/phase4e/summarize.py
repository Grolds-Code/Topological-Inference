"""Field-weighted summaries, with one row per random permutation in replay.csv."""
import gzip
from collections import defaultdict
import csv
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).parent


def save(name, header, rows):
    with (ROOT/name).open('w',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)


def main():
    groups, paired = defaultdict(list), defaultdict(dict)
    with gzip.open(ROOT/'replay.csv.gz','rt') as f:
        for r in csv.DictReader(f):
            key = r['region'],r['stage'],r['rule']
            groups[key].append(r)
            if key[1]=='unit' and key[2] in ('pair','frozen'):
                paired[(key[0],r['area'],r['label'],r['hidden'])][key[2]] = r
    table = []
    for key, rows in sorted(groups.items()):
        def avg(k):
            return round(mean(float(r[k]) for r in rows),6)
        pct = mean(int(r['settled'])/int(r['initial']) for r in rows)
        table.append([*key,len(rows),avg('visits'),avg('minutes'),avg('true'),round(pct,6),
                      sum(int(r['apparent']) for r in rows),
                      sum(r['apparent']=='1' and r['true']=='0' for r in rows),
                      sum(int(r['wrong'])>0 for r in rows),sum(int(r['wrong']) for r in rows),
                      sum(int(r['lost'])>0 for r in rows),sum(r['lost']!='-1' for r in rows)])
    save('summary.csv','region stage rule runs mean_visits mean_minutes true_rate settled_fraction apparent false_pass fields_wrong wrong_answers fragile assessed',table)
    contrasts = []
    for region in ('Kenya','NC'):
        cases = [v for k,v in paired.items() if k[0]==region]
        if len(cases) != len(groups[region,'unit','pair']):
            raise ValueError('duplicate case')
        def delta(field):
            return [int(c['pair'][field])-int(c['frozen'][field]) for c in cases]
        v, s = delta('visits'), delta('true')
        contrasts.append([region,len(cases),sum(x<0 for x in v),sum(x==0 for x in v),
                          sum(x>0 for x in v),sum(v),sum(x>0 for x in s),sum(x<0 for x in s)])
    save('paired.csv','region fields fewer tied more visit_difference gained_success lost_success',contrasts)


if __name__=='__main__':
    main()
