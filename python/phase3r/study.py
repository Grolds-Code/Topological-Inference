"""Primary replay and first-ten sensitivity experiments."""
from pathlib import Path
import csv
import sys
import numpy as np
from phase3n.study import load
from phase3q.study import scenarios
from phase3q.policies import trace, singles
from .design import unknown, count, plan, stress, compare_cost

ROOT = Path(__file__).parent


def save(name,header,rows):
    with (ROOT/name).open('w',newline='') as out:
        w = csv.writer(out,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)


def cost_table(name,costs):
    save(name,'area mask model rule ambiguous isolated resolved resolved_isolated minutes visits',
         [[*key,*vals[:4].astype(int),round(vals[4],5),int(vals[5])] for key,vals in costs.items()])


def run(areas):
    rng = np.random.default_rng(1372103)
    errors = np.random.default_rng(1372104)
    costs,noise,paired = {},{},[]
    for county,mode,draw,d,keep,f,degree,states,u,truth in scenarios(areas):
        m = count(unknown(f,states,u))
        if not m:
            continue
        ids = list(singles(u))
        orders = [[ids[i] for i in rng.permutation(len(ids))] for _ in range(10)]
        if mode=='random' and draw>=10:
            continue
        def observe(x):
            return [bool(y&x) for y in truth]
        old,visits = plan(f,states,u,degree,observe)
        assert old[0]==trace(f,states,u,degree,observe)[-1]
        if draw<10:
            for rule,vals in compare_cost(f,states,u,degree,observe,d,2*d,keep):
                costs.setdefault((county,mode,'direct',rule),np.zeros(6))[:] += vals
            noise.setdefault((county,mode),np.zeros(7,int))[:] += [
                1,m,old[0],*stress(f,states,u,truth,visits,errors)]
        if mode=='cluster':
            baseline = sum(trace(f,states,u,degree,observe,o)[-1] for o in orders)
            new,_ = plan(f,states,u,degree,observe,'pair')
            paired.append([county,draw,m,baseline,old[0],new[0]])
    save('cluster.csv','county draw ambiguous random_sum10 greedy pair',paired)
    save('errors.csv','county mask draws ambiguous clean naive naive_wrong robust robust_wrong',
         [[*k,*v] for k,v in noise.items()])
    cost_table('costs.csv',costs)
    a = np.array([r[2:] for r in paired])
    assert tuple(a.sum(0)[:3])==(16988,83630,14787)
    print('cluster totals',a.sum(0))
    fail = 10*a[:,2]<a[:,1]
    assert fail.sum()==73
    for group in (fail,~fail):
        print('pair versus random wins ties losses',
              [sum(np.sign(10*a[group,3]-a[group,1])==v) for v in (1,0,-1)])
    print('error stress',sum(noise.values()))
    for rule in ('gain','ratio','weighted'):
        print(rule,sum(v for k,v in costs.items() if k[-1]==rule))


if __name__=='__main__':
    run(load(sys.argv[1] if len(sys.argv)>1 else None))
