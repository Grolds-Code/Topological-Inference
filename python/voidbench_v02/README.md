# VoidBench 0.2 | Which audit site should come second?

[Prospective protocol](PROTOCOL.md) · [Primary output](results.txt) · [Exploratory replay](followup.txt) · [Map decisions](maps.csv.gz)

**Decision.** Keep depth as the reference ranking. On the same candidate set, persistence reduced expected confirmation by **2.505 percentage points** (paired simulation 95% interval −2.683 to −2.327). The locked promotion rule required a lower bound above +1 point. This result applies to this design and budget. It does not order all topological methods.

## Why pair worlds?

For each map, two disjoint regions A and B have the same multiplicative reduction $`q`$ in the reported event rate. Given a positive baseline intensity $`\lambda`$, world 1 has reporting $`q`$ in A and incidence $`q\lambda`$ in B. Elsewhere reporting is complete and incidence is $`\lambda`$ unless modified above. World 2 swaps the mechanisms. Independent Poisson thinning gives the same observed law in each cell and period. Even a perfect detector of both depressions cannot infer which one is suppressed from these reports. We draw the shared reports once. Only the evaluator sees the masks.

For two simultaneous audits let $`a`$ and $`b`$ count visits in each region. With independent sensitivity $`s`$, equal weight on the worlds and no reward for false confirmations, expected success is

```math
U=1-\frac{(1-s)^a+(1-s)^b}{2}=\frac{s(a+b)}{2}-\frac{s^2}{2}\mathbf{1}_{\lbrace \max(a,b)=2\rbrace}.
```

Subtract the average chance of missing the target from one. The indicator equals one only if both visits go to the same candidate region. The last term discounts the repeated visit.

This second equality follows by expanding the three possible counts 0, 1 and 2. It gives a useful diagnostic. At $`s=0.85`$ a split across both regions earns 0.85, two visits to one earn 0.48875 and one useful visit earns 0.425. An oracle knowing both masks can attain 0.85. The score is a probability of at least one true confirmation averaged over causes. It is neither a field accuracy nor a posterior estimate. The same identity underlies the sensitivity analysis. No novelty claim is made for the algebra.

Persistence reduced repeated visits to one region from 3.82% to 0.21%, yet it also reduced visits to both regions from 44.60% to 42.28%. Its avoidance of repeat visits did not offset more visits outside both regions. Of 40,000 maps the secondary choice changed on 14,088. Persistence won 2,812, tied 31,570 and lost 5,618. The direction held for all five tested audit sensitivities from 0.5 to 1.0.

## Results on 40,000 affected test maps

| Policy | Perfect reach (%) | Expected confirmation (%) |
|---|---:|---:|
| Uniform random | 12.14 | 10.37 |
| Lowest raw ratios | 52.64 | 46.99 |
| Separated smoothed minima | 66.00 | 56.28 |
| Poisson scan | 60.42 | 51.40 |
| Depth, matched candidates | 65.64 | 56.04 |
| Relative persistence, matched candidates | 62.97 | 53.53 |
| Exterior-connected persistence | 70.57 | 60.06 |
| Multiscale | 60.54 | 51.47 |
| Temporal zigzag score | 66.69 | 56.71 |
| Gamma–Poisson rate baseline | 52.83 | 47.90 |

Only the depth versus relative persistence contrast was primary. Eight equally weighted strata have 5,000 independent maps each. For paired differences $`d`$, $`\mathrm{SE}=\frac18\sqrt{\sum_{h=1}^{8}s_h^2/5000}`$. Here $`s_h^2`$ is the sample variance of the within-map differences in stratum $`h`$. Averaging eight independent stratum means divides the combined standard error by eight. Intervals use $`1.96\,\mathrm{SE}`$ and address Monte Carlo noise only. Secondary comparisons have no multiplicity correction. The outcome differs from v0.1, which used other generators and one realised cause. Percentages should not be compared across versions.

## Boundary effects and an adversarial check

The exterior rule performed best among the initial ten on average. It reached just 44.87% expected confirmation on edge gaps versus 74.33% for spacing. On the other seven families its mean advantage over spacing was 8.52 points. Reweighting only the edge proportion and keeping the other seven equally frequent reverses that advantage at about **22.4% edge maps**. This descriptive crossover is specific to this simulation.

The post hoc replay gave the exterior candidate set to depth ranking. Depth scored 60.55% versus 60.06% for persistence (persistence minus depth −0.49 points, interval −0.65 to −0.34). Thus candidate eligibility can explain the apparent overall gain. On 5,000 fresh maps with two radius-two disks, uniformly proposed centres conditioned on disjointness, clipping allowed, constant exposure 19 and $`q=0.45`$, spacing scored 84.93%, exterior depth 72.54% and exterior persistence 68.45%. Several factors changed together. This is a stress test, not an isolated estimate of location bias. The follow-up is outside the frozen test and excluded from primary estimates.

## Failure of alert calibration

A separate scan alert exceeded the ordinary-clean calibration threshold on 205/5,000 ordinary clean and 3,858/5,000 strongly correlated clean maps. It also fired on just 26/5,000 sparse affected maps. The stressed background has higher log-risk amplitude at the same smoothing scale. This is not a pure change in correlation length. The threshold is the higher empirical 95th percentile of 2,000 independent ordinary clean scans. It does not gate selections. The scanner assumes a much simpler background than the generator. **Do not use this threshold for operational decisions.** Next, compare nuisance-aware nulls and estimate calibration by exposure and background variation on independent controls.

## Methods and scope

* The 15 × 15 grid uses heterogeneous lognormal exposure, a smoothed risk field and a spatially noisy proxy denominator. Reports are independent Poisson draws conditional on intensities. Three periods share the background. Only moving masks shift by one cell per step. Truth is the latest footprint. The two regions are separated by a central strip in the primary design. Disk, edge, crescent, winding, irregular, sparse, correlated and moving families are synthetic stress tests, not independent real datasets.
* The primary pair starts at the latest global minimum of smoothed counts divided by smoothed proxy exposure (Gaussian sigma 1). The finite bars of the eight-connected closed-pixel sublevel filtration supply positive-lifetime secondary minima. Ties use row order. The lower ratio or longer lifetime wins respectively. If empty, use the lowest ratio at distance at least four. No such fallback was needed for the primary pair.
* The efficient merge algorithm computes H0 by elder rule. Its finite bars also represent relative H1 for the dual superlevel complex with an always-present perimeter frame, reversing endpoints and signs. A separate [relative chain reducer](relative.py) explicitly quotients frame cells over F2. Tests compare interval multisets on 100 tied grids. With an immortal exterior root, boundary components merge with the outside. The resulting bars agree with ordinary H1 of the dual unpadded superlevel complex in our checks. H0 and dual H1 are alternate representations here, not independent evidence. See [dual digital constructions](https://arxiv.org/abs/2102.11397).
* Multiscale sums lifetime at sigma 1 with the largest lifetime within one pixel per axis at 0.6 and 1.5. This is a proximity heuristic. The temporal policy thresholds smoothed ratios below 0.75. For each $`A\to A\cup B\leftarrow B`$ zigzag, full-span H0 rank counts union components touched by both endpoints. A current candidate gets a lifetime multiplier of 1 plus a recent link indicator plus a link via a previous component that touched the earliest period. This is a local zigzag summary, not a full temporal barcode or trajectory inference. See [zigzag persistence](https://arxiv.org/abs/0812.0197).
* Random samples without replacement. Raw uses the two lowest current ratios. Spaced uses a four-cell minimum distance. Scan maximises the one-sided Poisson deficit likelihood ratio on clipped radius 1–3 disks, then repeats with centres at least four cells apart. The Bayesian comparator ranks posterior probability that the reported rate multiplier is below 0.75 using a $`\operatorname{Gamma}(4,\mathrm{rate}=4)`$ prior, conditional on the proxy. It does not separate reporting from incidence. Only the temporal method uses earlier observations.
* The internal protocol froze hypotheses, sample sizes, primary rules and acceptance threshold before outcomes. Exact nuisance parameters and exploratory implementations were chosen during coding. No external preregistration or clinical validation. There is no learned deployment model, no human data and no field recommendation.

## Reproduce

From the parent python directory in a fresh Python 3.12 environment with the pinned requirements, run

    python -m pip install -r requirements.txt
    python -m unittest discover -v
    python -m voidbench_v02.analysis
    python -m voidbench_v02.followup

To regenerate the archive run `python -m voidbench_v02.study` before analysis. This overwrites maps.csv.gz and uses six processes. The committed gzip SHA-256 is `a268c0346489c3038e293bbf08b20c6ca7a85a804a8540bb27da1a292504cfe2`. Compression bytes may vary across environments. Source seed 260024. Recreate a map with study.simulate(family, id, split). Split 0 is calibration, split 1 evaluation. Each row stores family, index, scan statistic, finite secondary count, two zero-based row-major cell indices per policy and integer allocation codes 3a+b. Recover counts by integer division and remainder by three. Follow-up uses a separate stream keyed by 45 for the fresh challenge. Its assertions compare encoded allocation counts for exterior and spaced against all original affected rows.
