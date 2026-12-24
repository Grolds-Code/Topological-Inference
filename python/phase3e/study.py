from pathlib import Path
import csv
import numpy as np
from .engine import catalogue,solve,tree,evaluate


def sequential(p,n=200,threshold=160.):
    """Return P(blocked call), P(passable call) and expected draws."""
    mass=np.ones(1)
    high=low=cost=0.
    for t in range(1,n+1):
        cost+=mass.sum()
        mass=np.convolve(mass,[1-p,p])
        k=np.arange(t+1)
        def reject(q):
            return k*np.log(q/.30)+(t-k)*np.log((1-q)/.70)>=np.log(threshold)
        h,l=reject(.5),reject(.125)
        assert not (h&l).any()
        high+=mass[h].sum()
        low+=mass[l].sum()
        mass[h|l]=0
    return np.array([high,low,cost])


def run():
    channel=np.array([sequential(.5),sequential(.125)])
    print('channel blocked, passable, expected draws',channel)
    rows=[]
    for fam,i,grid,sites,y,p,c in catalogue():
        policies,opt=solve(y,p,c)
        policies['priority']=tuple(policies['priority'])
        policies['fixed_skip']=tuple(policies['fixed'])
        for key,pol in policies.items():
            t=tree(y,pol,len(p))
            cost,answered,wrong=evaluate(t,y,p,c)
            assert abs(answered-1)<1e-10 and wrong==0
            if key in ['adaptive','fixed','priority']:
                j=['adaptive','fixed','priority'].index(key)
                assert abs(cost-opt[j])<1e-9
            assert cost>=opt[0]-1e-9 and opt[0]>=opt[-1]-1e-9
            reverse=evaluate(t,y,1-p,c)[0]
            mixed=sum(evaluate(t,y,p+d,c)[0]/2 for d in (-.12,.12))
            observed=evaluate(t,y,p,c,channel)
            biased=evaluate(t,y,p,c,channel[[1,1]])
            rows.append([fam,i,key,cost,opt[-1],reverse,mixed,*observed,*biased])
    with (Path(__file__).parent/'layouts.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('family id policy cost certificate reverse mixture draws_cost answer error biased_cost biased_answer biased_error'.split())
        w.writerows(rows)
    for f in ['all','spokes','mixed','exits']:
        x={key:np.array([r[3:] for r in rows if (f=='all' or r[0]==f) and r[2]==key]) for key in policies}
        print(f,'mean cost,certificate,reverse,mixture,weighted draws,answer,error,biased cost,answer,error')
        for key,a in x.items():
            print(key,*np.round(a.mean(0),7))
        for key in ('fixed','priority','fixed_skip'):
            d=x[key]-x['adaptive']
            print(key,'saving %, wins, reverse losses, mixture losses',
                  round(100*d[:,0].sum()/x[key][:,0].sum(),5),sum(d[:,0]>1e-9),
                  sum(d[:,2]<-1e-9),sum(d[:,3]<-1e-9))


if __name__=='__main__':
    run()
