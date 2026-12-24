"""Slow reference: H1 of (K_t, frame) by explicit relative chain reduction."""
import numpy as np
from voidbench.topology import complex_cells


def relative_intervals(field):
    """Superlevel thresholds expressed as negative field values.

    Surround the data vertices with an always-present one-dimensional frame.
    In the quotient, omit frame vertices and edges, retaining all square faces.
    """
    a = np.asarray(field,dtype=float)
    if a.ndim!=2 or not a.size or not np.isfinite(a).all():
        raise ValueError('finite 2D field required')
    v = np.pad(-a,1,constant_values=-np.inf)
    cells = complex_cells(*v.shape)
    z = v.ravel()
    time = [max(z[i] for i in vs) for vs,_ in cells]
    order = sorted((i for i,t in enumerate(time) if np.isfinite(t)),key=time.__getitem__)
    bit = {}
    pivots = {}
    intervals = []
    for k,j in enumerate(order):
        bit[j] = 1<<k
        boundary = cells[j][1]
        col = 0
        for face in boundary:
            col ^= bit.get(face,0)
        while col:
            low = col.bit_length()-1
            if low in pivots:
                col ^= pivots[low]
            else:
                pivots[low] = col
                birth = time[order[low]]
                if len(boundary)==4 and birth<time[j]:
                    intervals.append((birth,time[j]))
                break
    return sorted(intervals)
