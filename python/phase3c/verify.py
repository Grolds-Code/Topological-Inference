"""Check published map decisions without rerunning the model."""
import numpy as np
from .run import ROOT,NAMES,FAMILIES
from voidbench_v02.analysis import contrast


def run():
    x=np.unpackbits(np.fromfile(ROOT/'decisions.bin',dtype=np.uint8).reshape(-1,2),
                    bitorder='little',axis=1).astype(int)
    assert x.shape==(160000,16) and not x[:,14:].any()
    a,o,s,m,od,sd,md=np.split(x[:,:14],[40000,50000,60000,100000,110000,120000])
    assert np.array_equal(a[:,2:10],m[:,2:10])
    print('method affected controls (ordinary, stressed, mimic), degraded controls')
    for j,name in enumerate(NAMES+['joint25','audit25']):
        print(name,*[v[:,j].sum() for v in (a,o,s,m,od,sd,md)])
    d=(a[:,0]-a[:,1]).reshape(len(FAMILIES)-2,5000)
    print('primary pp and interval',*np.round(100*contrast(d),5))


if __name__=='__main__':
    run()
