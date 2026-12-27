"""Single-flag fixed subsets and adaptive decisions under independent fair bits."""
from functools import lru_cache
from itertools import combinations
import csv
import sys
from phase3n.study import FLAGS, load
from .study import ROOT, scenarios
from .policies import ambiguity, ranking, singles


def benchmark(flood, state, hidden, degree, observe, budget=5):
    live, starts = state
    size = hidden.bit_count()
    budget = min(size,budget)
    m = ambiguity(flood, live, hidden, starts)
    if not m:
        return [0]*9

    @lru_cache(None)
    def gain(p,u):
        return m-ambiguity(flood,p,u,starts)

    @lru_cache(None)
    def tree(p,u):
        # Sum over 2^remaining observations, padding resolved branches.
        left = budget - size + u.bit_count()
        value = gain(p,u)
        if not left or value==m:
            return value << left, 0
        best = -1
        for x in singles(u):
            score = tree(p,u^x)[0]+tree(p|x,u^x)[0]
            if score > best:
                best, choice = score,x
        return best,choice

    def greedy(p,u):
        left = budget - size + u.bit_count()
        value = gain(p,u)
        if not left or value==m:
            return value << left
        x = ranking(flood,[(p,starts)],u,degree)[0]
        return greedy(p,u^x)+greedy(p|x,u^x)

    def actual(optimal):
        p,u = live,hidden
        for _ in range(budget):
            if gain(p,u)==m:
                break
            x = tree(p,u)[1] if optimal else ranking(flood,[(p,starts)],u,degree)[0]
            if observe(x):
                p |= x
            u ^= x
        return gain(p,u)

    subsets = list(combinations(singles(hidden),budget))
    scores = []
    for subset in subsets:
        mask = sum(subset)
        t = mask
        score = 0
        while True:
            score += gain(live|t,hidden^mask)
            if t==0:
                break
            t = (t-1)&mask
        scores.append(score)
    idx = scores.index(max(scores))
    optimum = tree(live,hidden)[0]
    heuristic = greedy(live,hidden)
    assert max(max(scores),heuristic)<=optimum<=m*(1<<budget)
    scale = 1<<budget
    expected = [sum(scores)/len(scores)/scale,heuristic/scale,scores[idx]/scale,optimum/scale]
    # Historical replay of each independently fixed subset, after optimisation.
    observed = [gain(live | sum(x for x in subset if observe(x)),hidden^sum(subset))
                for subset in subsets]
    result = [m,*expected,sum(observed)/len(observed),actual(False),observed[idx],actual(True)]
    tree.cache_clear()
    gain.cache_clear()
    return result


def run(areas):
    data = {}
    for county,mode,draw,_,_,flood,degree,states,hidden,truth in scenarios(areas):
        if draw>=10 or not 6<=hidden.bit_count()<=8:
            continue
        for flag,state,y in zip(FLAGS,states,truth):
            values = benchmark(flood,state,hidden,degree,lambda x:bool(y&x))
            data.setdefault((county,mode,hidden.bit_count()),[]).append(values)
    return data


def report(data):
    with (ROOT/'benchmark.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(('county mask hidden ambiguous_fields adaptive_advantage_fields ambiguous '
                         'model_random model_greedy model_fixed model_tree '
                         'replay_random replay_greedy replay_fixed replay_tree').split())
        for key,rows in data.items():
            writer.writerow([*key,sum(r[0]>0 for r in rows),sum(r[4]>r[3] for r in rows),
                             *map(sum,zip(*rows))])
    for mode in ('random','cluster'):
        rows = [r for k,v in data.items() if k[1]==mode for r in v]
        print(mode,'fields',len(rows),'ambiguous fields',sum(r[0]>0 for r in rows),
              'tree beats fixed in model',sum(r[4]>r[3] for r in rows))
        print('ambiguous, model then replay (uniform, greedy, fixed, tree)',*map(sum,zip(*rows)))


if __name__=='__main__':
    report(run(load(sys.argv[1] if len(sys.argv)>1 else None)))
