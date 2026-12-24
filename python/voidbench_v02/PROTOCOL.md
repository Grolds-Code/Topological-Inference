# VoidBench 0.2 | Prospective internal protocol

Freeze this design on python-pilot before examining any evaluation outcomes. This is a public versioned plan, not third-party preregistration. All observations are simulated. No v0.1 test records enter this study.

## Estimand and controls

50,000 independently seeded 15 by 15 landscapes, 5,000 each in ten equally weighted strata. Eight affected strata each have two disjoint depressions A and B. In one hypothetical world A is underreported and B genuinely low. In the other, their causes reverse. Both worlds share identical reported intensities over all three periods. Use the same reports for both. Never count these paired worlds as independent observations. Two further strata are clean controls with ordinary and strongly correlated backgrounds.

One audit per selected cell, two distinct cells chosen simultaneously. With independent 85% verification sensitivity, the primary map score is the mean over the two worlds of 1 minus 0.15 raised to the number of visits to the suppressed region. A false positive never earns credit. Report reach with perfect verification separately. A secondary clean alert uses the largest local deficit statistic and a separate 2,000-map ordinary-clean calibration at the 95th percentile. No gating of primary picks. Report clean false alerts separately by background.

## Locked comparisons

Primary contrast is boundary-aware finite persistence minus local depth. Use a smoothed recent report/exposure ratio (Gaussian sigma 1), the same global minimum first, then the same remaining eight-neighbour minima. Rank by elder-rule lifetime before merging into an older component versus lowest ratio. Resolve ties by row order and fall back to the lowest ratio at distance at least four if needed. Keep the global component separate. No tuning on these outcomes.

Report equal-stratum paired mean and normal 95% interval using independent within-stratum map variances. Require the lower bound to exceed +1 percentage point to recommend persistence. A negative or inconclusive result stays public. All other comparisons are exploratory, including subgroups and scale choices.

## Stress tests

Use compact disks, edge gaps, crescents, thin winding bands, irregular blobs, sparse exposure, correlated risk and moving disks. Generate heterogeneous denominators, multiplicative risk variation and noisy exposure proxies. Score the latest period. Use independent random streams keyed by 260024, split, stratum and replicate. Compare random, raw, separated, conventional scan, exterior-connected persistence, multi-scale persistence, a temporal zigzag summary and a Bayesian rate baseline. The Bayesian model estimates reported intensity only. No method sees the masks or world labels.

Test synthetic analytical controls, known topology, a boundary counterexample, reproducibility and decision budgets. Publish code, per-map decisions, aggregate scores, adverse findings and deviations. A prospective replication with new mechanisms is required before claiming generality.
