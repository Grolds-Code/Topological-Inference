# VoidBench 0.3 research foundations | How much can a threshold fix?

[Prior work](REVIEW.md) · [Sources](SOURCES.md) · [Search log](search.tsv) · [Proofs and counterexamples](THEORY.md) · [Tests](test_research.py)

**Decision.** Change the score before investing in a new threshold. On this simulator, a single fixed cutoff on the existing Poisson deficit scan cannot provide both a 5% stressed false-alarm rate and high average affected-map detection. The bound below concerns map alarms, not the two-audit decisions in v0.2.

## Two complementary checks

1. **Construct a conservative rule.** Freeze the v0.2 scan rounded to eight decimal places. Take 2,000 fresh clean maps per background using split 310. For a 5% false-alarm target and 95% simultaneous confidence, use rank 1,920 of each group and take their maximum. The result is 123.5006301. On the previously examined v0.2 archive the comparison is exploratory.

| Rule | Ordinary clean alarms | Stressed clean alarms | Affected maps flagged |
|---|---:|---:|---:|
| Original cutoff 40.90073037 | 205/5,000 | 3,858/5,000 | 21,668/40,000 |
| Two-background cutoff 123.5006301 | 0/5,000 | 177/5,000 | 3,405/40,000 |

The second rule covers the two specified laws and their mixtures under the assumptions in Proposition 3. It triggered on zero of 5,000 sparse affected maps. A low alarm rate alone is inadequate. These observed fractions are distinct from the confidence guarantee.

2. **Bound what retuning could achieve.** Independently use 3,000 fresh stressed clean maps (split 311) and 1,000 fresh affected maps per family (split 312). The lower order statistic at rank 2,826 is 113.02216283. Only 900 of 8,000 affected scores exceed that floor. Adding a one-sided Hoeffding margin gives a **95% upper confidence limit of 12.77%** for the equal-family mean power of any deterministic common strict cutoff satisfying the stressed population size constraint of 5%. See Proposition 4. The two confidence statements are separate, each at 95%. This is a simulator-specific result for a fixed score, not a claim about all detectors. No real records, clinical validation or external preregistration.

The test generator is unchanged from [v0.2](../voidbench_v02/study.py). The stressed null increases the amplitude of the smooth log-risk field, not its correlation length. Both clean controls lack intrinsic low-incidence decoys. A clean mimic with genuine deficits in both regions would create a stricter impossibility case.

## Reproduction

From the parent python directory with the pinned requirements, run

    python -m unittest discover -v
    python -m research.calibration
    python -m research.ceiling

Compare stdout with [replay.txt](replay.txt) and [ceiling.txt](ceiling.txt). The first analysis reuses the v0.2 map archive. All fresh draws are regenerated deterministically. The two scripts add 15,000 simulations in total. Seven new tests include cross-checks of scan equivalence, tied scores, rank direction, small samples, latent topology twins and finite search examples. Numerical checks complement the proofs. No formal proof assistant was used.

## Next design decision

Freeze a nuisance-aware score against correlation-adjusted baselines, with clean low-incidence mimics, before testing on fresh simulations. Use controls for both reporting failure and genuine low incidence. If the objective is at least one confirmation under a hard budget, require an informative secondary channel before funding adaptive search. See Proposition 5. This is the mathematical foundation for v0.3, not a release of the full engine.
