# TDA Engine | Python research pilot 0.1

[Phase 4F](phase4f/README.md) tests what five readings can certify under report and network errors. [Proofs](phase4f/THEORY.md) · [Results](phase4f/coverage.csv) · [Python solver](phase4f/robust.py)

[Phase 4E](phase4e/README.md) replays adaptive verification on Kenyan and North Carolina graphs, including travel prices, erroneous observations and later updates. [Paired counts](phase4e/paired.csv) · [Durability](phase4e/durability.csv)

[Phase 4D](phase4d/README.md) computes the minimum verification budget for reliable checks and exact answers. [Derivations](phase4d/THEORY.md) · [Python solver](phase4d/design.py) · [Policy replay](phase4d/replay.txt)

[Phase 4C](phase4c/README.md) studies how many answers must be checked together. [General criterion](phase4c/THEORY.md) · [Graph enumeration](phase4c/results.txt) · [Python solver](phase4c/hierarchy.py)

[Phase 4B](phase4b/README.md) characterises when pairwise checks suffice. [Candidate theorem](phase4b/THEORY.md) · [Independent geography](phase4b/confirmed.csv) · [Prior art](phase4b/PRIOR_ART.md)

[Phase 4A](phase4a/README.md) compares pairwise checks with full-map feasibility. [Working paper](phase4a/MANUSCRIPT.md) · [Prior art](phase4a/REVIEW.md) · [Conflict witnesses](phase4a/conflicts.csv)

[Phase 3R](phase3r/README.md) tests paired inspection planning, travel budgets, isolated locations, reporting errors and transfer to a second geography. [Methods and replication](phase3r/METHODS.md)

[Phase 3Q](phase3q/README.md) compares which missing wards to inspect under a five-observation budget. [Budget curves](phase3q/resolution.svg) · [Exact benchmark](phase3q/benchmark.csv) · [Guarantees and counterexamples](phase3q/THEORY.md)

[Phase 3P](phase3p/README.md) finds the fewest answer changes needed for a coherent map and measures their cost in accuracy. [Recovery limits](phase3p/THEORY.md) · [Affected scenarios](phase3p/affected.csv)

[Phase 3O](phase3o/README.md) tests whether individually possible connections can coexist on one map. [Paper](phase3o/paper.pdf) · [Replication](phase3o/README.md#reproduction) · [Validation plan](phase3o/SHORTLIST.md)

[Phase 3N](phase3n/README.md) examines controlled deletions across 47 county graphs, Nairobi road sensitivity and Siaya transfer. [Working manuscript](phase3n/MANUSCRIPT.md) · [Collaboration proposal](phase3n/PARTNERSHIP.md)

[Phase 3M](phase3m/README.md) examines missing service flags on a Kisumu facility snapshot and tests how rebuilding links changes connectivity. [Methods and limitations](phase3m/METHODS.md).

[Phase 3L](phase3l/README.md) tests nested spatial search and shows how aggregation can hide an opening. See the [working methods manuscript](phase3l/METHODS_DRAFT.md).

[Phase 3K](phase3k/README.md) compares minimum-cut audit placement, pruning and adaptive checks under separate location and event limits. See the [proofs and limitations](phase3k/THEORY.md).

[Phase 3J](phase3j/README.md) tests when an independent audit at one site can calibrate a biased map. See the [identifiability results](phase3j/THEORY.md) and [paired controls](phase3j/follow.txt).

[Phase 3I](phase3i/README.md) evaluates sequential confirmation under a fixed audit budget. See the [error guarantee](phase3i/THEORY.md) and [2027 Kenya feasibility concept](phase3i/PILOT_2027.md).

[Phase 3H](phase3h/README.md) separates the effects of budget allocation, unknown-rate scouting and marked persistence. See the [weighted separator bound](phase3h/THEORY.md) and [validation design](phase3h/VALIDATION.md).

[Phase 3G](phase3g/README.md) tests adaptive recovery of hidden enclosures and derives [sampling limits](phase3g/THEORY.md) from possible escape paths.

[Phase 3F](phase3f/README.md) tests independent verification of spatial enclosures, sample cost and the failure of checks under shared selection bias.

[Phase 3E](phase3e/README.md) separates the value of skipping irrelevant audits from the value of changing their order, including exact small-grid and sequential verification checks.

[Phase 3D](phase3d/README.md) tests when three linked registries and a biased audit can identify a spatial enclosure. Includes exact counterexamples and a path-based decision rule.

[Phase 3C](phase3c/README.md) compares spatial Bayesian evidence with an audit-only model on paired maps and tests sensitivity to registry quality.

[VoidBench 0.3 research foundations](research/README.md) cover identifiability, audit design and a finite-sample power limit for a fixed scan threshold.

[VoidBench v0.2](voidbench_v02/README.md) tests persistence against depth on identical candidates across 50,000 paired-world and control maps. See the protocol, negative primary result and calibration stress tests.

[VoidBench v0.1](voidbench/README.md) expands this pilot to 10,000 test maps and compares $`H_0`$ and $`H_1`$ with spatial baselines.

Can two independent audits reach a hidden reporting failure when an equally convincing low-count area has a different cause?

**Finding.** In 2,000 simulated maps, a five-cell separation rule reached the failure on 1,864 maps. The persistence strategy reached it on 1,806. This is an exploratory experiment with synthetic counts. It does not validate any method for field use.

## Reproduce

Tested with Python 3.12.16. In a fresh virtual environment, run from this directory.

    python -m pip install -r requirements.txt
    python -m unittest -v
    python experiment.py
    python sensitivity.py

The first script overwrites trials.csv and prints the summary in results.txt. The second reproduces sensitivity.txt. Seed 20261224. Each CSV row records the two design parameters, replicate within that stratum and five binary outcomes. Maps are generated in sequence. Seven checks cover mathematical controls, small H0 examples, budget and replay. No patient data or R dependencies.

## What the observations can establish

Let $`N`$ be Poisson with mean $`\lambda`$. Each event is independently recorded with probability $`p`$. Conditional on $`N`$, the reported count $`Y`$ is binomial. Its probability generating function is $`\mathbb E[z^Y]=\mathbb E[(1-p+pz)^N]=\exp(\lambda p(z-1))`$. The product is the average number of reports because each true event has the same chance of being recorded. Thus $`Y`$ is Poisson with mean $`\lambda p`$. Under independent cells, equal products cell by cell imply identical joint laws. Every statistic computed from those observations alone inherits the equality, including persistence diagrams. Randomisation independent of the world cannot improve discrimination.

| World | Mean events | Reporting probability | Mean observed |
|---|---:|---:|---:|
| A, reference | 20 | 1 | 20 |
| B, low incidence | 5 | 1 | 5 |
| C, missed reports | 20 | 0.25 | 5 |
| D, higher incidence | 40 | 0.125 | 5 |

A is a distinct reference. With equal priors on B/C/D, the best possible classification accuracy is 1/3. This is an elementary consequence of thinning, with no claim of novelty. If the observed mean $`\mu`$ is known and reporting is bounded between $`\ell`$ and $`u`$ with $`\ell>0`$, compatible incidence means span $`[\mu/u,\mu/\ell]`$. For $`\mu=5`$ and $`p`$ between 0.125 and 1, that is 5 to 40. Finite data add sampling uncertainty. If reporting can be zero, observed silence alone cannot rule out positive incidence.

### What independent verification adds

Suppose an independent and representative registry supplies n true events from the same process. We check how many were recorded. Assume perfect linkage, constant $`p`$ within each world and independent checks. For each possible match count k, take the largest of the three binomial probability masses, sum over k, then divide by three. This is exact optimal average accuracy for these three known alternatives. It is an idealised calculation, separate from selecting two map locations.

| Verified events | Accuracy |
|---:|---:|
| 0 | 33.33% |
| 5 | 75.82% |
| 25 | 86.36% |
| 100 | 96.55% |

These are neither recommended sample sizes nor empirical field estimates. Verification bias, unknown reporting rates and linkage error can change the result substantially.

## Paired spatial experiment

Each 25 by 25 map has two circular regions with equal radius and centres at least 10 cells apart. Centres are uniform on the interior integer square 4 through 20 subject to separation. Background mean incidence is 20 with complete reporting. One region has incidence 20 and reporting q. The other has incidence 20q and complete reporting. Conditional on the centres, swapping their causes leaves the observed law unchanged. The algorithms receive only reported counts. Each chooses two distinct cells before seeing any audit outcome. A hit means at least one falls inside the suppressed region. This measures reach. It assumes a subsequent audit could verify the cause perfectly. Choosing both regions can score a hit even though the algorithm cannot tell them apart.

All smoothed methods use a Gaussian filter with standard deviation one cell. The spaced method chooses the lowest smoothed count followed by the lowest at least five cells away. H0 tracks connected components of sublevel sets on a four-neighbour grid. Components merge at a saddle and the older survives. We select the global minimum and the birth cell of the longest finite positive bar, falling back to spacing if none exists. No H1 claim is made.

| Radius | q | Random | Two lowest raw | Two lowest smoothed | Spaced | H0 |
|---|---:|---:|---:|---:|---:|---:|
| 2 | .25 | 3.2% | 71.2% | 94.4% | 100% | 100% |
| 2 | .75 | 4.0% | 35.2% | 55.4% | 77.4% | 72.2% |
| 3 | .25 | 10.6% | 76.6% | 60.4% | 100% | 100% |
| 3 | .75 | 9.0% | 56.4% | 55.8% | 95.4% | 89.0% |
| Mean | | 6.7% | 59.85% | 66.5% | 93.2% | 90.3% |

Each row uses 500 independent maps shared across methods. H0 minus spaced averaged −2.9 percentage points. The approximate pooled paired normal interval is −3.79 to −2.01 points using the sample standard deviation of map-level differences divided by $`\sqrt{2000}`$ and multiplier 1.96. It describes simulation variability only. Perfect observed hit rates do not establish perfect population performance.

The design favours separation. Both regions are compact, well separated and equal in size. In a post hoc replay, spacing of 2 cells achieved 87.5%, 3 cells 91.75%, and 4 through 10 at the tested settings 92.95–93.5%. This is sensitivity analysis on the same maps. It cannot select a general-purpose spacing parameter. Raw count ties follow row order. All maps contain a failure, so false alarms cannot be estimated.

## Where the literature leaves room

This targeted review establishes relevant precedents. It does not establish priority or exhaust the literature.

* [Stoner and colleagues, under-reporting in count data](https://arxiv.org/abs/1809.00544) use informative reporting information in a hierarchical model. Include a prior sensitivity analysis before interpreting estimated reporting rates.
* [Fithian and colleagues, pooled survey and collection data](https://doi.org/10.1111/2041-210X.12242) model sampling bias using complementary data sources. Check whether audit inclusion is independent of routine reporting.
* [Diggle and colleagues, preferential sampling](https://doi.org/10.1111/j.1467-9876.2009.00701.x) motivate modelling site selection. Record inclusion probabilities and retain a random audit arm.
* [Partial identification with missing data](https://www.sciencedirect.com/science/article/pii/S0888613X04001124) motivates reporting compatible ranges when point estimates depend on unverified assumptions.
* [Hickok, density-scaled filtered complexes](https://arxiv.org/abs/2112.03334) studies topology under nonuniform sampling. Test whether density correction removes the signal of interest when missingness itself changes density.

## Next study

Test whether multiscale persistence improves coverage of distinct verified failures per unit cost when the number, size and spacing of gaps are unknown. First review prior work on spatial survey design, adaptive sampling and topological active learning. Freeze methods on development simulations. Reserve new seeds and entire shape families for final evaluation.

Include no-failure maps, isolated and overlapping regions, irregular boundaries, unequal exposure, correlated background variation, unreliable audits and multiple budgets. Compare spatially balanced sampling, local minima with tuned separation, spatial count models, H0 and an ablation removing persistence ranking. Give all methods identical inputs, budgets and tuning opportunities. Report distinct verified regions reached, wasted audits, false alerts on clean maps, uncertainty and runtime. Include an option to abstain.

Continue with topology only if it adds reproducible utility over tuned baselines on held-out families. Otherwise retain the simpler method and publish the boundary conditions. Seek independent replication and approved aggregate validation before any field trial.
