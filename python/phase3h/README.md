# Phase 3H · What actually improves enclosure recovery?

**Spend unused scouting draws on independent confirmation. Keep the shortest verified escape path as the default for further research.** The marked persistence policy passed its positive-recovery criterion, but its choice of escape path substantially reduced correct negative calls.

[Locked design](PROTOCOL.md) · [Full tables](results.txt) · [Marked persistence and lower bound](THEORY.md) · [Hybrid follow-up](FOLLOWUP.md) · [Field validation plan](VALIDATION.md)

## Main comparison

Each 9×9 map uses the [3G generator](../phase3g/study.py) with independent low probabilities drawn uniformly from .06 to .19 and high probabilities from .46 to .68. No routine observations enter the policies. An enclosure means the centre is low and has no low path to the edge at threshold .30. The target is one marked feature. We do not reconstruct all holes or infer disease incidence.

Each policy can spend 1,960 additional draws, including up to 810 on scouting. Confirmation freezes one claim and tests its directions on fresh data using [Phase 3F](../phase3f/README.md). The original policy leaves unused scouting draws unspent. Recycling increases actual spending under the same cap. Unknown-rate scouting uses a standardized count deviation to stop locally, with no claim of sequential significance. The marked policy tracks the centre's relative $`H_0`$ interval over thresholds, choosing a small separating frontier or a minimum-bottleneck path. This varies rate threshold at fixed spatial resolution.

| Policy | Enclosures / 2,053 | Absences / 1,947 | Abstain | Mean draws |
|---|---:|---:|---:|---:|
| Original 3G fixed reserve | 1,338 | 1,769 | 893 | 1,470 |
| Same scout, recycled budget | 1,587 | 1,793 | 620 | 1,956 |
| Unknown rates, shortest path | 1,652 | 1,852 | 496 | 1,956 |
| Unknown rates, marked persistence | 1,660 | 1,245 | 1,095 | 1,955 |
| Uniform, graph smoothing | 3 | 255 | 3,742 | 1,960 |
| Uniform, raw rates | 354 | 1,067 | 2,579 | 1,957 |

All six policies recorded zero wrong calls on these 4,000 maps. For the marked rule the one-sided exact 95% upper bound was 0.075% per map in each primary run. This does not guarantee the same rate among answers or in new settings.

The marked rule improved enclosure recovery over the fixed reserve by 15.68 percentage points (paired normal 95% interval 13.87–17.50). On 4,000 fresh maps from the same generator the gain was 17.00 points (15.12–18.87). The contributions in the primary run were +12.13 from recycling, +3.17 from changing the scout, and +0.39 from changing the topological readout. The last increment was +0.25 in replication with an interval crossing zero. These are ordered comparisons. Recycling spent about 486 more observations per map.

The spatial baseline minimizes squared error plus a graph Laplacian penalty with strength chosen by leave-one-site-out prediction. At zero strength the held-out prediction uses the limit from positive penalties. It can smooth away a narrow barrier. Its tuning objective concerns rate predictions, not enclosure recovery. On smooth fields it correctly confirmed 676 absences versus 692 for the shortest-path method. That scenario contained only six enclosures. This is a single comparator, distinct from a full [Bayesian spatial disease model](https://arxiv.org/abs/1601.01180).

## Why the primary winner is a poor default

In the primary run the marked policy added eight true enclosure calls over the unknown-rate shortest-path rule but lost 607 correct absences. A low bottleneck can reflect unsampled vertices coded as zero. The [new-seed follow-up](follow.txt) found 1,412 of 1,957 marked escape paths touched unvisited sites, versus 148 shortest paths. This association does not isolate the effect of path length.

A hybrid uses marked frontiers only for enclosure. On 4,000 new maps it made 3,506 correct decisions, versus 3,501 for the simpler rule and 2,875 for full persistence. All other decisions were abstentions. The locked normal interval for the hybrid gain was +0.015 to +0.235 points. Only five maps differed in correctness, all favouring hybrid. An exact two-sided paired sign test gives $`2(1/2)^5=0.0625`$. Under equal odds, all five must favour the same method to be this extreme, and either direction counts. The normal approximation is fragile here. The evidence does not justify preferring the more complex rule yet.

## Stress tests and limitations

- Larger grid and interior at the original cap gave only 48/485 enclosures for both unknown-rate methods. Doubling the cap on standard geometry gave 463/499 for shortest paths. These are different populations.
- With ten-event clusters and within-block correlation .25, the marked rule recovered 69/477. Its nominal independent-event test is invalid here. Using one event per independent full block kept only eight answers in 1,000 maps and confirmed no enclosures.
- Under spatially shared underreporting the marked rule made 429 wrong calls in 893 answers. The shortest-path rule made 472 in 965. Independent draws from the same biased mechanism cannot validate the true map.
- All 17,000 maps are simulated. No external validation, priority claim or operational deployment is implied. The [next study](VALIDATION.md) requires an independently characterised sampling frame.

## Reproduce

From python/ with Python 3.12.16 and the pinned NumPy and SciPy requirements. Study and follow overwrite their archives.

~~~sh
export OPENBLAS_NUM_THREADS=1
python -m phase3h.study | diff - phase3h/results.txt
python -m phase3h.follow | diff - phase3h/follow.txt
python -m phase3h.information | diff - phase3h/bounds.txt
python -m unittest discover
~~~

Load records.npz with numpy.load and allow_pickle=False. Arrays keyed by scenario contain truth followed by groups of five in result order (decision, scouting draws, site count, allocated confirmation draws per site, proposed label). The one-per-block policy consumes the allocated draws and uses the first event of each complete block. Read follow.bin with numpy.fromfile using signed int8 and reshape to (4000,7). Rows contain truth then decision and unvisited indicator for ordinary, marked and hybrid. Indicator −1 means no escape path was proposed. Decisions are −1 abstain, 0 absent and 1 enclosed. Seeds reproduce observations. Tests compare filtration endpoints against independent boundary propagation and preserve Phase 3G behaviour at the original cap.
