# Phase 3D | Three registers can share one blind spot

[Locked protocol](PROTOCOL.md) · [Mathematics](THEORY.md) · [Results](results.txt) · [All 360 strata and rule combinations](cells.csv) · [Path sensitivity](frontier.txt) · [Independent audit calculation](anchor.txt)

**Finding.** Three linked registers and even an arbitrarily large verification sample can have identical data distributions in a map with an enclosed region and a map without one. This requires a specific selection mechanism. The construction is a stress test of assumptions, not evidence for its prevalence. No real population data are used.

## Locked primary study

On 20,000 independently generated maps, the bounded-selection procedure made 5,793 decisions (28.965%), abstained 14,207 times and made no wrong definitive decisions. The one-sided 95% exact upper bound on unconditional error is 0.01498%. Simultaneous interval coverage was 19,689/20,000. Both locked criteria passed, but only 304 decisions affirmed enclosure. The other 5,489 ruled it out. This is not a deployment recommendation.

The primary stream samples five shapes and two valid selection regimes independently and uniformly. Each 7×7 map has 200 known-event draws per cell, or 9,800 total. Only audit counts are needed by this rule. Linked histories provide no additional information in the matched design and are simulated for the factorial comparator. Unlike Phase 3C the target here is a spatial enclosure, not any suppression on a map. The 30% cutoff is a research convention.

## Where confidence fails

Each row below uses 10,000 maps with equal weight across five shapes. The decision rule assumes relative audit inclusion in [0.5,1]. The hidden regime uses 1/7 on high-missingness sites and 1 elsewhere. The last two columns must be read together.

| Actual selection | Audits per site | Answered | Wrong per map | Wrong among answers |
|---|---:|---:|---:|---:|
| Equal | 200 | 22.87% | 0% | 0% |
| Half | 200 | 35.89% | 0% | 0% |
| Quarter | 200 | 40.00% | 0.01% | 0.025% |
| Hidden | 50 | 0% | 0% | Undefined |
| Hidden | 200 | 0.29% | 0.14% | 48.28% |
| Hidden | 1,000 | 99.97% | 40.00% | 40.01% |

At 1,000 draws under hidden selection, the rule rejected enclosure on all 4,000 true enclosed maps. Expanding the bounds to [1/7,1] caused abstention on every hidden map at that size. The oracle using the true ratios answered 99.99% with zero errors. The oracle has information unavailable to the other methods. In the quarter regime at 1,000 draws the bounded rule had zero wrong decisions **and zero simultaneous coverage**. Correct binary answers can coexist with seriously wrong estimated fields.

The primary pass conceals a class imbalance in decisions. In the factorial half-selection regime at 200 draws, neither of the two enclosed families received a single definitive answer. Uncertainty about the inclusion mechanism is a first-order design consideration. The simple plug-in gave zero errors under equal selection at this size but 38.21% under half selection. The loglinear comparator always answered and missed every enclosure in these simulations. The visible table was deliberately matched across worlds.

## Design and scope

The [prospective plan](https://github.com/Grolds-Code/Topological-Inference/commit/d86bf51c880d9a66deb20e11feb0c1b1ca642bb7) preceded outcome inspection. This was internal versioning, not third-party registration. The separate factorial run comprises 120,000 simulated audit maps, with shared visible table draws across conditions within each sample size. The 360 CSV rows are 60 conditions times six rules. Do not treat reused tables or methods as independent replications. Cells have fixed truth determined by shape. Conditional audit draws use the binomial model in the theory. The selector sees neither the hidden shape nor the true inclusion ratios except in the oracle. The path algorithm, common-r comparison and exact anchor sample sizes are secondary mathematical analyses. The reference method uses direct reachability.

Assumptions include fixed audit sample sizes, event-level independence within sites, perfect linkage, correctly identified true events and a known target centre. No field data, linkage errors, changing capture over time, multiple-centre search correction or estimated shared-bias model. Prospective external validation would need documented inclusion, overlap and linkage quality. Large audit sizes here illustrate limits rather than feasible budgets.

## Prior work and originality

* [Aleshin-Guendel and colleagues](https://pubmed.ncbi.nlm.nih.gov/38456546/) discuss the identifying assumption in population estimation. Overlap data alone cannot test every identifying assumption.
* [Dependence-robust capture–recapture intervals](https://pmc.ncbi.nlm.nih.gov/articles/PMC10646701/) motivate sensitivity sets. Here the restriction concerns the separate audit's relative inclusion.
* [Anchor-stream design](https://doi.org/10.1093/aje/kwad177) motivates independent sampling. Our two-point check is a simplified hypothetical design.
* [Bendich and colleagues](https://archive.intlpress.com/site/pub/files/_fulltext/journals/hha/2013/0015/0001/HHA-2013-0015-0001-a003.pdf) study robust level-set topology. The present criterion is specifically a four-neighbour marked-cell escape test.

The proposed contribution to examine further is the explicit inclusion-ratio boundary for an enclosure under shared versus spatially varying selection. This is a derivation for this model. Novelty relative to robust excursion sets, bottleneck paths and sensitivity analysis remains unverified.

## Reproduce

From the parent python directory with the pinned requirements:

    python -m unittest discover -v
    python -m phase3d.study
    python -m phase3d.frontier
    python -m phase3d.anchor

Compare stdout to results.txt, frontier.txt and anchor.txt. The study overwrites cells.csv. Its columns give per-cell audit size, regime, shape, rule, total maps, definitive answers, wrong definitive answers, positive declarations and simultaneous coverage count (blank for point estimators). Subtract answers from total for abstentions. Divide errors by answers only when nonzero. Source seed 331704. Tests include exhaustive small grids, two independent decision algorithms, exact binomial sample-size checks and common-ratio enumeration.
