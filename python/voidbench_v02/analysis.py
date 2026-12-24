"""Summarise map-level decisions, integrating out independent audit noise."""
import csv
import gzip
import numpy as np
from .methods import NAMES
from .study import ROOT, FAMILIES


def score(codes,sensitivity=.85):
    a,b = codes//3,codes%3
    if np.any((codes<0)|(a+b>2)):
        raise ValueError('invalid allocation')
    return 1-((1-sensitivity)**a+(1-sensitivity)**b)/2


def contrast(d):
    # rows are independent strata with the same simulation count
    se = np.sqrt(d.var(axis=1,ddof=1).sum()/d.shape[1])/len(d)
    return np.array([d.mean(),d.mean()-1.96*se,d.mean()+1.96*se])


def read():
    with gzip.open(ROOT/'maps.csv.gz','rt') as fp:
        rows = csv.reader(fp)
        header = next(rows)
        assert header[-10:]==NAMES
        data = []
        for j,r in enumerate(rows):
            f = 'clean' if j<2000 else FAMILIES[(j-2000)//5000]
            assert r[:3]==[str(int(j>=2000)),f,str(j if j<2000 else (j-2000)%5000)]
            data.append(list(map(float,r[3:])))
    assert len(data)==52000
    x = np.array(data)
    assert np.isfinite(x).all()
    return x[:2000,0],x[2000:].reshape(10,5000,-1)


def run():
    cal,x = read()
    threshold = np.quantile(cal,.95,method='higher')
    codes = x[:8,:,-10:].astype(int)
    assert not x[8:,:,-10:].any()
    scores = score(codes)
    print('Threshold',threshold)
    print('Family, scan alerts /5000, mean confirmed percent in order',*NAMES)
    for k,f in enumerate(FAMILIES):
        print(f,int((x[k,:,0]>threshold).sum()),*(np.round(scores[k].mean(0)*100,4) if k<8 else []))
    print('Method, reach %, confirmed %, both regions %, repeat same region %')
    for j,m in enumerate(NAMES):
        c = codes[:,:,j]
        print(m,*np.round(100*np.array([score(c,1).mean(),scores[:,:,j].mean(),
                                          (c==4).mean(),np.isin(c,[2,6]).mean()]),5))
    d = scores[:,:,5]-scores[:,:,4]
    print('Primary difference pp, lower, upper',*np.round(100*contrast(d),6))
    print('Wins ties losses',int((d>0).sum()),int((d==0).sum()),int((d<0).sum()))
    print('Secondary site changed',int((x[:8,:,11]!=x[:8,:,13]).sum()))
    print('No secondary minima',int((x[:8,:,1]==0).sum()))
    print('Sensitivity, paired difference pp')
    for s in [.5,.7,.85,.95,1.]:
        v = score(codes,s)
        print(s,round(100*(v[:,:,5]-v[:,:,4]).mean(),6))
    print('Family, difference pp, exploratory interval')
    for f,row in zip(FAMILIES,d):
        print(f,*np.round(100*contrast(row[None]),5))


if __name__=='__main__':
    run()
