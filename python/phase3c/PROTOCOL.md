# Phase 3C prospective internal protocol

Lock this plan before scoring maps. No external preregistration. Study question: does spatial count evidence improve map-level detection of reporting suppression given the SAME independent verification as a pure verification model?

## Samples

Use v0.2 simulator, fresh splits 330 (calibration) and 331 (evaluation), final period only. Generate 5,000 independent landscapes per affected family (eight families). Pair each with a clean mimic with identical observed counts and noisy exposure. One uniformly chosen depression has suppression in the case. Both depressions have genuine low incidence in the mimic. Add 10,000 ordinary and 10,000 stressed clean controls. This gives 100,000 evaluation records from 60,000 independent landscapes. Keep twins paired in inference. Independent calibration uses 4,000 ordinary, 4,000 stressed and 4,000 balanced pooled mimics. No tuning.

Each map receives four independent registry checks per 3×3 tile, 25 tiles. Each check represents an independently known event at a uniformly sampled cell with replacement. Capture is 0.95 outside the suppressed mask and 0.95 times the generator's reduction inside. Simulate latent incidence as expected reports divided by capture. The separate verification stream assumes representative sampling within cells and correct linkage. Never reveal latent masks, family or true exposure to a detector.

## Locked primary contrast

Bayesian joint map log likelihood ratio versus audit-only log likelihood ratio with identical tile/patch prior. Uniform candidate over 25 single tiles and 16 contiguous 2×2 tile blocks, multiplier uniform over 0.40, 0.65, 0.85. Under the alternative the patch represents suppression. Under the null mix a baseline and a genuine incidence depression equally. Gamma latent tile rate (shape and rate 16), independent lognormal exposure error (log SD 0.16) and a shared map rate factor (log SD 0.18), both mean one. Integrate both lognormals with seven-node Gauss-Hermite rules. Use no estimated nuisance parameters. Report quadrature sensitivity on a deterministic subset. This is a working model, deliberately different from the generator.

Strict cutoffs use the maximum of three one-sided tolerance limits from research/calibration.py at 5% type-I error, Bonferroni calibration error .05/(3×2) per primary method and null group. A single cutoff per method. Primary endpoint is equal-family affected-map alert probability difference, joint minus audit-only. Report paired stratified 95% normal interval conditional on calibrated thresholds. Require lower endpoint above +1 percentage point to recommend fusion and no observed primary clean-group rate above 5%. No model switches. Other scores and subgroups exploratory. Report false alarms, paired discordance and area under ROC on affected vs pooled mimics. No claims about localisation or field performance.

## Secondary and failure tests

Include raw and smoothed deficits, Poisson scan, spatially standardised scan, variance-adjusted counts, gamma rate, persistence, count-only Bayesian spatial model, audit minimum and pooled checks. Use simultaneous conservative thresholds for exploratory scores separately. Count-only methods must give exactly equal scores on twins. Test reduced verification quality by dropping clean capture to 0.90 with frozen thresholds. Compare seven versus higher quadrature order. Repeat under smaller audit budgets if practical. Record limitations, test software and publish adverse outcomes. Do not pool degraded controls into the original guarantee.
