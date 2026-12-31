"""Synthetic families and reproducible optimum budgets."""
from phase4c.hierarchy import network
from .design import Design


def star(m, spare=False, k=2):
    gates = set(range(1, m+1))
    p = {0} | set(range(m+1, 2*m+1))
    links = [(v, w) for v in gates for w in (0, v+m)]
    if spare:
        gates.add(2*m+1)
        links.append((0, 2*m+1))
    return Design(network(2*m+1+int(spare), links), p, gates, gates, p, k)


def switch(m, k=2):
    # Site 0 is the switch. Targets A and B have labels 1..2m.
    a = set(range(1, m+1))
    b = set(range(m+1, 2*m+1))
    centre = 4*m+1
    p = set(range(2*m+1, centre+1))
    links = [(i, 2*m+i) for i in a | b]
    links += [(centre, i) for i in a]
    links += [(0, j) for j in b | {centre} | {2*m+i for i in a}]
    return Design(network(centre+1, links), p, a | b | {0}, a | b, p, k)


def budgets(problem):
    return tuple((len(problem.fixed(g)), problem.adaptive(g)[0])
                 for g in ('now', 'durable', 'truth'))


if __name__ == '__main__':
    print('family m k now_fixed now_adaptive durable_fixed durable_adaptive truth_fixed truth_adaptive')
    for name, make in [('star', star), ('spare', lambda m, k: star(m, True, k)),
                       ('switch', switch)]:
        for m in (2, 3, 4):
            for k in (2, 3):
                z = make(m, k=k)
                print(name, m, k, *(x for pair in budgets(z) for x in pair), flush=True)
