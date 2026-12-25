"""Exploratory out-of-family geometry and a Gaussian kernel comparator."""
import numpy as np
from scipy.ndimage import gaussian_filter
from phase3d.bounds import enclosed
from phase3f.verify import propose,verify
from .study import adaptive,spread,ROOT


def challenge(size=4000):
    geo,scout,check = map(np.random.default_rng,np.random.SeedSequence(950133).spawn(3))
    grid = geo.random((size,9,9))<.46
    grid[:,4,4] = False
    truth = enclosed(grid)
    records = []
    for high,y in zip(grid,truth):
        p = np.where(high.ravel(),.5,.125)
        prefix = (scout.random((81,410))<p[:,None]).cumsum(axis=1,dtype=np.int16)
        surface = gaussian_filter(prefix[:,9].reshape(9,9)/10,sigma=.65,mode='reflect')
        labels = [spread(prefix,False)[0],surface>.30,spread(prefix,True)[0],adaptive(prefix,9)[0]]
        row = [int(y)]
        for label in labels:
            c = propose(label.reshape(9,9))
            m = 1150//len(c.sites)
            x = check.binomial(m,p[list(c.sites)])
            row.append(verify(c,x,m))
        records.append(row)
    return np.asarray(records,dtype='i1')


if __name__=='__main__':
    a = challenge()
    a.tofile(ROOT/'challenge.bin')
    y = a[:,0]
    print('irregular independent sites',len(y),'enclosed',y.sum())
    print('method TP TN wrong abstain')
    for name,d in zip(('uniform','Gaussian','uncertain','adaptive'),a[:,1:].T):
        print(name,((d==1)&(y==1)).sum(),((d==0)&(y==0)).sum(),
              ((d>=0)&(d!=y)).sum(),(d<0).sum())
