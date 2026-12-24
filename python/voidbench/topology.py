"""Exact finite persistence on a rectangular lower-star cubical complex over F2."""
from functools import lru_cache
from typing import NamedTuple
import numpy as np


class Bar(NamedTuple):
    dim: int
    birth: float
    death: float
    vertex: int  # H0 birth vertex or H1 filling vertex


@lru_cache(None)
def complex_cells(h, w):
    cells = [((i,), ()) for i in range(h*w)]
    edges = {}
    for i in range(h*w):
        for j in (i+1 if i%w+1<w else None, i+w if i+w<h*w else None):
            if j is not None:
                edges[i,j] = len(cells)
                cells.append(((i,j), (i,j)))
    for i in range(h*w):
        if i%w+1<w and i+w+1<h*w:
            cells.append(((i,i+1,i+w,i+w+1),
                          (edges[i,i+1],edges[i,i+w],edges[i+1,i+w+1],edges[i+w,i+w+1])))
    return tuple(cells)


def diagram(field):
    """Return positive-length bars including the essential component."""
    a = np.asarray(field, dtype=float)
    if a.ndim != 2 or not a.size or not np.isfinite(a).all():
        raise ValueError('Expected a finite nonempty 2D field')
    z = a.ravel().tolist()
    cells = complex_cells(*a.shape)
    values = [max(z[v] for v in vertices) for vertices, _ in cells]
    # Stable order places faces before cofaces at equal filtration values.
    order = sorted(range(len(cells)), key=values.__getitem__)
    bits = [0]*len(order)
    pivots = {}
    bars = [Bar(0,min(z),float('inf'),z.index(min(z)))]
    for j, cell in enumerate(order):
        bits[cell] = 1 << j
        vertices, boundary = cells[cell]
        col = 0
        for face in boundary:
            col ^= bits[face]
        while col:
            low = col.bit_length()-1
            if low in pivots:
                col ^= pivots[low]
                continue
            pivots[low] = col
            born = order[low]
            if values[born] < values[cell]:
                dim = int(len(boundary)==4)
                v = max(vertices,key=z.__getitem__) if dim else born
                bars.append(Bar(dim,values[born],values[cell],v))
            break
    return bars
