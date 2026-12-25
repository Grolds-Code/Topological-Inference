"""Build compressed records from raw simulation outputs."""
import numpy as np
from .study import ROOT,CASES


def pack():
    data = {name:np.fromfile(ROOT/(name+'.bin'),'<i2').reshape(-1,17) for name in CASES}
    data['challenge'] = np.fromfile(ROOT/'challenge.bin','i1').reshape(-1,5)
    np.savez_compressed(ROOT/'records.npz',**data)


if __name__=='__main__':
    pack()
