# Phase 3I · How long should a spatial audit keep sampling?

On the two main simulation runs, sequential confirmation used about half the observations of the prior fixed rule and returned more correct answers. The improvement came from changing how a proposed spatial claim is checked. Both methods started with exactly the same claim. **When the fresh sample inherited a geographical blind spot, the sequential rule made 375 wrong decisions in 741 answers.**

[Locked protocol](PROTOCOL.md) · [Full tables](results.txt) · [Proof and assumptions](THEORY.md) · [Kenya feasibility concept](PILOT_2027.md) · [Code for one-event-at-a-time checks](online.py)

## What counts as success?

On a four-neighbour lattice, high sites have a missed-event probability above .30. A true enclosure has a low centre with no low path to the boundary. We measure the fraction of **all maps** correctly answered, counting abstentions against recovery. We separately require that gains preserve recovery among true enclosures. This single connectivity property cannot identify causes or estimate disease prevalence.

Two fresh seeds each generate 3,000 maps from the same [3H family](../phase3h/README.md). Low rates are uniform on [.06,.19] and high rates on [.46,.68]. On each 9×9 map, up to 810 of 1,960 draws locate a path or barrier. New independent observations verify that frozen proposal. A sequential test stops at each site once its evidence reaches 20, transferring the remaining budget to subsequent sites. If the budget is exhausted before all sites pass, abstain. A representative verification stream is essential.

| First run | Enclosures / 1,478 | Absences / 1,522 | Wrong | Abstain | Mean observations |
|---|---:|---:|---:|---:|---:|
| Phase 3H equal confirmation | 1,220 | 1,465 | 0 | 315 | 1,956.23 |
| Static inverse KL allocation | 1,031 | 1,387 | 0 | 582 | 1,955.15 |
| Adaptive scout + sequential checks | 1,372 | 1,474 | 0 | 154 | 910.52 |
| Uniform scout + sequential checks | 270 | 884 | 0 | 1,846 | 1,625.76 |
| Spatial GP scout + sequential checks | 181 | 812 | 0 | 2,007 | 1,669.74 |

The first three arms isolate verification. Static allocation gives more observations to sites estimated close to the threshold by inverse clipped Bernoulli divergence. It performed worse here. The other arms use uniform scouting with raw rates or the posterior mode of a fixed binomial logistic Gaussian process. They use the same graph readout and sequential verifier. The GP prior has length one, variance two and diagonal noise .5 on the latent logits. This single prior is a reference, not a comparison against all Bayesian spatial methods. No comparison isolates a benefit of persistent homology.

| Prespecified comparison | Primary | Replication |
|---|---:|---:|
| Correct maps, sequential vs base | 2,846 vs 2,685 | 2,821 vs 2,615 |
| Paired improvement, percentage points (95% normal interval) | 5.37 (4.56–6.17) | 6.87 (5.96–7.77) |
| Enclosure recovery, sequential | 92.83% | 91.99% |
| Enclosure gain, points (95% normal interval) | 10.28 (8.74–11.83) | 12.95 (11.25–14.65) |
| Mean observation reduction | 53.46% | 52.87% |
| Wrong among sequential answers | 0 / 2,846 | 0 / 2,821 |

Both runs passed the [internal criteria](PROTOCOL.md). Each had a one-sided exact 95% upper bound of 0.100% on wrong decisions per map. The two runs share code and geometry. Neither is an external replication. Observation counts exclude transport and setup. The 95th percentile still reached 1,960 in both runs.

## Stress tests

| Scenario, 750 maps each | Sequential enclosure recovery | Correct absences | Wrong | Abstained |
|---|---:|---:|---:|---:|
| Larger grid and interior | 45 / 358 | 178 | 0 | 527 |
| Smooth Gaussian fields | 0 / 6 | 517 | 0 | 233 |
| Clusters of ten | 16 / 385 | 92 | 0 | 642 |
| Shared geographical bias | 0 / 381 | 366 | 375 | 9 |
| Rates .28 and .32 | 0 / 357 | 3 | 4 | 743 |

Near the threshold, four wrong calls out of seven answers illustrate the difference between low marginal error and reliability among answers. Cluster checks charge ten draws per independent block mean. The naive fixed tests in that scenario violate their sampling model. Shared bias multiplies event odds by 1/7 inside the central 7×7 square in both streams. A second draw from that source does not identify the true probability.

The [scalar reference](online.py) abstains without consuming data if representativeness is unconfirmed. This is a caller assertion, not a diagnostic. The simulations deliberately bypass that safeguard for the shared-bias stress test. Do not use this research implementation for operational decisions.

## Reproduction

From python/ use Python 3.12.16 with the pinned NumPy and SciPy versions. Study and checks regenerate records.npz and information.csv.

~~~sh
export OPENBLAS_NUM_THREADS=1
python -m phase3i.study | diff - phase3i/results.txt
python -m phase3i.checks | diff - phase3i/checks.txt
python -m phase3i.replay | diff - phase3i/replay.txt
python -m unittest discover
~~~

Read records.npz using numpy.load with allow_pickle=False. Each scenario has 14 columns. First is truth. Five pairs of decision and total draws follow in table order, then adaptive scout cost, certificate size and proposed label. Decisions use −1 abstain, 0 absence and 1 enclosure. Seeds regenerate raw events. The [replay](replay.py) replaces the vectorised verifier with scalar updates for all 6,000 main maps and the first 40 per stress case. It shares the simulator and scout. The [tests](test_policy.py) separately check boundaries, exhaustive short sequences, block accounting, streaming equivalence and archive summaries.
