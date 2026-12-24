"""Exploratory replay of test maps. Compare persistence to local depth."""
import numpy as np
from scipy.ndimage import gaussian_filter, minimum_filter
from .benchmark import FAMILIES, simulate, X, Y, OUT


def run():
    data = np.genfromtxt(OUT/'trials.csv',delimiter=',',names=True,dtype=None,encoding='utf8')
    results = []
    for f in FAMILIES[1:]:
        selected = data[data['family']==f]
        scores = []
        for i,row in enumerate(selected):
            assert i==row['id']
            y,e,m,c = simulate(f,i,2)
            z = gaussian_filter(y,1.2)/gaussian_filter(e,1.2)
            inside = (X>0)&(X<16)&(Y>0)&(Y<16)
            local = (z==minimum_filter(z,3))&inside
            a = z.argmin()
            local.flat[a] = False
            if not local.any():
                local = (X-X.flat[a])**2+(Y-Y.flat[a])**2>=25
            b = np.where(local,z,np.inf).argmin()
            scores.append([int(m[[a,b]].any()),int((m&c)[[a,b]].any()),
                           row['hybrid_hit'],row['hybrid_verified']])
        results.append(scores)
        print(f,*np.mean(scores,axis=0))
    x = np.array(results)
    print('Depth reach, depth confirmed, hybrid reach, hybrid confirmed:',*x.mean(axis=(0,1)))
    for j in (0,1):
        d = x[:,:,j+2]-x[:,:,j]
        se = np.sqrt(d.var(axis=1,ddof=1).sum()/1000)/9
        print('Hybrid minus depth',d.mean(),d.mean()-1.96*se,d.mean()+1.96*se)


if __name__=='__main__':
    run()
