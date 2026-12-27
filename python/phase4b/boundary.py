"""Exact fixed-instance test using integer bitsets, no hidden-state enumeration."""
from phase3q.policies import bits, singles


def encode(adj):
    return tuple(bits(row) for row in adj)


def grow(graph, seeds, allowed):
    seen = todo = seeds & allowed
    fringe = 0
    while todo:
        x = todo & -todo
        row = graph[x.bit_length()-1]
        fringe |= row
        todo = (todo ^ x) | (row & allowed & ~seen)
        seen |= todo
    return seen, fringe & ~allowed


def inspect(graph, targets, p, u, query, guess=0):
    """Return counts and a full pair-admissible infeasible yes set when one exists.

    Graph is symmetric, targets/p/u/query/guess are integer masks.
    Observed closed vertices lie outside p | u. Query must be contained in p.
    """
    if p & u or query & ~p:
        raise ValueError('invalid retained, unknown or query sets')
    low = grow(graph, targets, p)[0] & query
    high = grow(graph, targets, p|u)[0] & query
    amb = high ^ low
    projected = (guess & amb) | low
    left = amb
    groups = []
    while left:
        component, fringe = grow(graph, left & -left, p)
        group = component & amb
        groups.append((group, fringe & u))
        left ^= group

    # Each exclusion closes a neighbourhood. One exclusion per component
    # suffices to compute all binary implications.
    implications = [low | g for g,_ in groups]
    for g,block in groups:
        can = grow(graph,targets,p|(u & ~block))[0]
        for j,(other,_) in enumerate(groups):
            if not can & other:
                implications[j] |= g

    def supports(v):
        block = 0
        for g,fringe in groups:
            if g & ~v:
                block |= fringe
        return not v & ~grow(graph,targets,p|(u & ~block))[0]

    witness = next((v for v in implications if not supports(v)),None)
    if any(projected & g and req & ~projected
           for (g,_),req in zip(groups,implications)):
        kind = 'pair'
    elif not supports(projected):
        kind = 'higher'
    else:
        kind = 'ok'
    return amb.bit_count(), len(groups), witness, kind
