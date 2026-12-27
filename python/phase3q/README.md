# Choosing which missing wards to inspect

**Two adaptive inspections per county draw settled 43,604 of 66,651 uncertain answers. Five uniformly selected inspections settled 34,758.9 on average.** At a budget of five the adaptive rule settled 61,384, leaving 5,267 unresolved. These are repeated connectivity questions in a historical simulation. Each draw receives its own budget.

[Design frozen before replay](PROTOCOL.md) · [Mathematical limits](THEORY.md) · [County results](counties.csv) · [Exact comparison](benchmark.csv) · [Draw comparisons](paired.csv)

![Cumulative share of ambiguous queries resolved by budget and deletion mechanism](resolution.svg)

## What was measured

The [prior study](../phase3p/README.md) showed how enforcing internal consistency could reduce accuracy. Here we leave the original graph unchanged and inspect missing labels. For a retained positive start, ask whether an open path leads to any open original boundary vertex. If the answer agrees with all unknowns open and all unknowns closed, it holds for every possible completion. An inspection settles a question only when it removes this ambiguity.

The replay uses 1,388 linked ward points across 47 counties. Within each county, the graph connects the three nearest neighbours symmetrically and adds a minimum spanning tree. We reuse 100 uniform and 100 spatially clustered deletion draws, each hiding about 30% of points with at least six retained. Eligible positive starts lie inside both the original and retained hulls. Of 299,535 repeated queries, 66,651 were initially ambiguous. Starts, targets and denominators remain fixed during follow-up. One inspection reveals the historical whole-day, holiday, weekend and late-night flags for one hidden ward. It can resolve several questions at once.

## Main comparison

| Rule | After two | After five | Share after five | Share after five when more than five wards hidden |
|---|---:|---:|---:|---:|
| Uniform random | 13,933.3 | 34,758.9 | 52.15% | 49.71% |
| Farthest first | 16,176 | 38,952 | 58.44% | 56.32% |
| Highest degree | 15,770 | 36,304 | 54.47% | 52.14% |
| Initial gain ranking | 40,292 | 55,190 | 82.80% | 81.93% |
| Adaptive gain ranking | 43,604 | 61,384 | 92.10% | 91.69% |

The uniform comparator averages ten random permutations per draw. Farthest first maximises distance to the nearest observed or previously selected site. Degree counts original neighbours. The gain rules try both possible answers for each schedule and sum how many queries each would settle, weighting open and closed equally. The initial rule fixes the entire order before any disclosure. The adaptive rule recalculates after every observation. A policy may stop when no uncertainty remains, carrying the final count forward. Its budget is a cap. See [implementation](policies.py).

The last column excludes 11 counties where the budget covers every hidden ward. Among the remaining 36 counties, adaptive inspection beat the random mean in all 36 under each deletion design at budget five. Random deletion yielded 46,597 of 49,663 settled queries (93.83%). Clustered deletion yielded 14,787 of 16,988 (87.04%). In Kisumu the corresponding counts were 1,071 of 1,075 and 420 of 441. This reflects the simulated graph and masking design. No field visit took place.

## Where the ranking lost

An exploratory [paired check](paired.py) excludes the 2,596 draws with zero initial ambiguity. It independently recomputes the adaptive answers at budgets two and five using set-based graph searches. Each row below compares the same 6,804 draws. The random comparator is a simulated mean and can vary with its seed.

| Adaptive rule versus comparator | More settled | Same | Fewer settled |
|---|---:|---:|---:|
| Two versus five random | 4,053 | 975 | 1,776 |
| Five versus five random | 5,517 | 1,213 | 74 |
| Five versus five initially ranked | 1,552 | 5,206 | 46 |

Of the 74 losses to random selection at equal budget, 73 occurred under clustered deletion. Clustered gaps merit separate testing with multi-step planning. These comparisons do not establish the mechanism of each loss. The 6,194 additional resolutions from updating the ranking were concentrated in a subset of draws.

## How close was greedy inspection to an optimum?

The following is a separate problem. A single observation reveals one schedule at one ward. The benchmark uses the first ten draws per design for 17 counties with six to eight hidden vertices, or 1,360 schedule fields. Of these, 535 had ambiguity, with 1,564 uncertain questions. Assume independent fair binary labels for planning and compare five observations. The fixed optimum evaluates whole subsets, whereas the initial ranking in the main study scores sites individually.

| Single-schedule method | Expected settled under fair labels | Settled under historical replay |
|---|---:|---:|
| Uniform over all subsets | 994.45 | 1,061.43 |
| Adaptive immediate gain | 1,540.22 | 1,548 |
| Optimal fixed subset | 1,523.38 | 1,541 |
| Optimal adaptive tree | 1,549.22 | 1,558 |

The optimal tree exceeded the optimal fixed set in expectation in 84 fields, 74 of them clustered. The greedy rule trailed the tree by nine expected answers across the benchmark. Its small observed gap is no general guarantee. Two parallel routes can make every individual inspection appear useless until a second inspection completes a path or a cut. The [proof](THEORY.md) shows that immediate-gain greedy can perform arbitrarily poorly. Even the best five inspections can guarantee zero progress on some graphs.

Exact policies use the first maximiser in ascending original index order. Replay evaluates the policies designed under the fair-label assumption. The historical labels never choose among tied optima. An optimal policy for the four-schedule joint problem was not computed.

## Interpretation and replication

Results are descriptive. Repeated starts and masks are dependent, the data have already been studied, and the historical flags, link geometry and fixed targets could be wrong. Inspecting a ward is assumed to be equally costly everywhere, fully informative and error-free. Counts weight questions equally. No inference about patients served, disease risk or real financial savings follows. Before a field study, compare against travel-cost-aware alternatives on independently collected and blinded records with a partner-defined target.

From the repository's python directory use the [prior environment](../phase3o/requirements.txt) and [input manifest](../phase3n/sources.json).

```sh
python -m pip install -r phase3o/requirements.txt
python -m phase3q.study > phase3q/results.txt
python -m phase3q.exact > phase3q/exact.txt
python -m phase3q.paired
python -m phase3q.plot
python -m unittest phase3q.test_policies
git diff --exit-code -- phase3q/*.csv phase3q/*.txt
```

The three study modules accept a directory of checksum-verified n_master and n_ward files, as used here. Otherwise the loader attempts direct GitHub downloads. The SVG may vary by rendering environment. [Tests](test_policies.py) independently enumerate full worlds on 80 small graphs, check observed-state calculations against set-based floods, compare exact policies across three budgets and reconcile county denominators with Phase 3O. [County columns](counties.csv) b1 through b5 give cumulative resolved counts. [Detailed output](results.txt) separates deletion designs and includes budgets that exceed the number hidden. [Benchmark output](exact.txt) separates model and historical performance.
