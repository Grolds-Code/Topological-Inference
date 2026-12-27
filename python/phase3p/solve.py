"""Exact minimum Hamming repair for open retained starts, fixed original targets."""
import numpy as np
from phase3o.joint import completion, project
from phase3o.repair import lists, reachable
from phase3m.network import flood


def nearest(g, targets, live, hidden, eligible, guess):
    """Return projected vector, ambiguity mask, and sorted optimal vectors.

    All outputs use full vertex indexing. Ineligible entries are False.
    Preconditions: symmetric Boolean adjacency, Boolean masks, set of target IDs.
    """
    if np.any(eligible & ~live) or np.any(hidden & live):
        raise ValueError('starts must be retained positives and hidden must be disjoint')
    low, high = reachable(lists(g), targets, np.stack([live, live | hidden]))
    q = eligible & project(low, guess, high)
    ambiguous = eligible & high & ~low
    if completion(g, targets, live, hidden, q, eligible & ~q) is not None:
        return q, ambiguous, [q]
    # A retained open component has one common answer. Group before branching.
    adj = lists(g)
    remaining = set(np.flatnonzero(ambiguous))
    groups = []
    while remaining:
        group = remaining & flood(adj, {min(remaining)}, live)
        remaining -= group
        groups.append(sorted(group))
    best = min(int(q[ambiguous].sum()), int((~q & ambiguous).sum()))
    solutions = []
    candidate = q.copy()

    def search(i, cost):
        nonlocal best
        if cost > best:
            return
        if i == len(groups):
            if completion(g, targets, live, hidden, candidate, eligible & ~candidate) is not None:
                if cost < best:
                    solutions.clear()
                    best = cost
                solutions.append(candidate.copy())
            return
        group = groups[i]
        for bit in (False, True):
            candidate[group] = bit
            search(i+1, cost + int((q[group] != bit).sum()))

    search(0, 0)
    if solutions:
        solutions.sort(key=lambda v: (v.sum(), tuple(v[eligible])))
        return q, ambiguous, solutions
    raise AssertionError('all-closed completion must be possible')


def check(g, targets, live, hidden, eligible, vector):
    """Verify a witness with independent transitive closure on its open vertices."""
    state = completion(g, targets, live, hidden, vector, eligible & ~vector)
    if state is None or not np.array_equal(state[~hidden], live[~hidden]):
        raise AssertionError('missing or invalid completion')
    m = (g | np.eye(len(g), dtype=bool)) & np.outer(state, state)
    for i in np.flatnonzero(state):
        m |= np.outer(m[:, i], m[i])
    if not np.array_equal(m[:, list(targets)].any(1) & eligible, vector):
        raise AssertionError('witness failed')
