# Phase 3F | Prospective internal design

Freeze on python-pilot before evaluation. Synthetic only. Is a single selected path or separator easier to verify than an entire uncertainty map? Can an independent sample detect disagreement between selection and verification? Use Phase 3D's marked low centre, threshold .30, four-neighbour paths and five shapes.

## Locked primary endpoint

20,000 independent maps, seed 331706, equal-probability random shape and discovery regime (equal inclusion, half inclusion, and hidden 1/7 selection on high sites), missed probabilities .125 and .50. Draw 200 biased discovery events per cell. Select one certificate from discovery proportions strictly above .30 as high. If centre high, verify that single site. Else choose a shortest low escape path if one exists, or the high frontier of the reachable component plus the low centre. Freeze this choice before verification.

Use at most 1,960 new representative independent events per policy per map. Allocate $`\lfloor1960/k\rfloor`$ to each of k selected sites. Answer only when all directional one-sided exact binomial tests at 5% support the certificate. Failure means abstention, no retry. Comparator uses 40 representative events at each of 49 sites with simultaneous 95% Bonferroni exact intervals and Phase 3D corner decision. Pair on map and discovery, using independent verification streams. Primary success requires a lower paired 95% normal confidence bound above +10 percentage points in correct definitive answers per map and a one-sided 95% exact upper bound below 5% on wrong answers per map. Report conditional errors, abstention and class-specific answers. This is a comparison of complete policies, not an isolated test of the underlying statistic.

## Secondary analyses

Separate discovery-only, per-site Bonferroni on the same certificate, and an envelope allowing up to 5% arbitrary iid contamination of verification events. Stress with near-threshold 0.28/0.32, a shared blind spot (both channels hide high sites), and independent checks under hidden discovery. Include a held-out comparison of discovery and verification distributions using a separate sentinel budget, paired no-shift control and identical-channel counterexample. A warning cannot establish which source is wrong. Report exact observational limits and data reuse counterexample. Check certificate logic against independent grid operations, boundary error bounds, and reproducibility. Exploratory results are not grounds for changing this primary rule.
