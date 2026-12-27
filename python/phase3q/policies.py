"""Integer bitsets use original vertex IDs. A state records opened and unknown bits."""
from functools import lru_cache


def bits(ids):
    return sum(1 << int(i) for i in set(ids))


def singles(mask):
    while mask:
        x = mask & -mask
        yield x
        mask ^= x


def flood_factory(adj, targets):
    neighbours = [bits(row) for row in adj]
    rim = bits(targets)

    @lru_cache(maxsize=32768)
    def flood(allowed):
        seen = todo = allowed & rim
        while todo:
            x = todo & -todo
            new = neighbours[x.bit_length()-1] & allowed & ~seen
            todo = (todo ^ x) | new
            seen |= new
        return seen
    return flood


def ambiguity(flood, live, hidden, starts):
    return ((flood(live | hidden) ^ flood(live)) & starts).bit_count()


def ranking(flood, states, hidden, degree):
    """Only observed positives, fixed starts and unknown locations are supplied."""
    def key(x):
        score = 0
        for live, starts in states:
            # Twice the expected gain under equal marginal outcome weights.
            score += ((flood(live | x) ^ flood(live)) & starts).bit_count()
            score += ((flood(live | hidden) ^ flood(live | (hidden ^ x))) & starts).bit_count()
        return (-score, -degree[x.bit_length()-1], x)
    return sorted(singles(hidden), key=key)


def trace(flood, states, hidden, degree, observe, order=None, budget=5):
    """Return cumulative gains. Only the simulator callback sees hidden values."""
    def remaining():
        return sum(ambiguity(flood, p, hidden, e) for p,e in states)
    initial = previous = remaining()
    gains = []
    for k in range(budget):
        if previous and hidden:
            x = order[k] if order is not None else ranking(flood, states, hidden, degree)[0]
            assert x & hidden and x.bit_count()==1
            outcome = observe(x)
            states = [(live | (x if value else 0), e)
                      for (live,e),value in zip(states,outcome,strict=True)]
            hidden ^= x
            current = remaining()
            assert 0 <= current <= previous
            previous = current
        gains.append(initial-previous)
    return gains


def geographic(dist, keep, budget=5):
    import numpy as np
    nearest = dist[:,keep].min(axis=1)
    nearest[keep] = -1
    order = []
    for _ in range(min(int((~keep).sum()), budget)):
        i = int(nearest.argmax())
        order.append(1 << i)
        nearest = np.minimum(nearest, dist[:,i])
        nearest[i] = -1
    return order
