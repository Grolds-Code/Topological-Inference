# Phase 3C | Can counts make independent verification more useful?

[Locked protocol](PROTOCOL.md) · [Likelihood](model.py) · [Results](results.txt) · [Calibration replay](robustness.txt) · [Numerical sensitivity](quadrature.txt) · [Decision archive](decisions.bin)

**Proceed to independent replication under changing registry quality.** With 100 independent registry checks per map, adding spatial counts raised affected-map alerts from 20,330 to 21,821 of 40,000. The paired gain was **3.7275 percentage points** (conditional 95% interval 3.3926 to 4.0624). The joint method alone flagged 3,139 maps and verification alone flagged 1,648 others. Both flagged 18,682. The locked decision rule passed under the assumed capture process. Neither approach maintained control under a five-point decline in clean registry matching.

## Study design

[Protocol commit](https://github.com/Grolds-Code/Topological-Inference/commit/cb7896b61f8da43730da0bcee24501659665e2ab). Internal prospective plan, no external registration. Synthetic data only. One map is the decision unit. Fresh v0.2 split 331 has 40,000 affected landscapes across eight equal strata. Each also supplies a clean twin with the same counts and proxy exposure. Another 20,000 clean landscapes bring the evaluation to 100,000 records from 60,000 independent landscapes. The degraded controls reuse those landscapes. Split 330 supplies 12,000 separate calibration records. No model training or test-set tuning.

The generator preserves v0.2's count process. In a case, one of two depressions chosen by fair coin has capture $`0.95q`$ and the rest of the map has capture 0.95. In a twin, capture is 0.95 everywhere. Here $`q`$ is the generator's reduction. True mean incidence is defined by reported intensity divided by capture. Poisson thinning gives the same observed count law, so we draw shared reports directly. The constructed twin has genuinely low incidence in both regions. No selector receives true incidence, $`q`$ or masks.

Four independent known events are sampled per 3×3 tile, with uniform cell selection with replacement and a fresh event each time. For a tile with affected fraction $`f`$, linkage success is Bernoulli with probability $`0.95(1-f+fq)`$. The simulation integrates out cell selection and couples twin results through identical uniform variates. This is uniform geographical sampling, not incidence-weighted sampling. It assumes a representative independent source even in sparse regions. The model sees only tile successes. These checks are separate from reported counts. We have no evidence that real registries meet these assumptions.

## Results

All entries except AUC are percentages. False alarms use 10,000 ordinary, 10,000 stressed and 40,000 mimic controls. AUC compares the affected and mimic score distributions with half credit for ties. It is descriptive and does not assume 80,000 independent landscapes.

| Policy | Affected | Ordinary | Stressed | Mimic | AUC |
|---|---:|---:|---:|---:|---:|
| Joint | 54.55 | 1.49 | 3.96 | 3.63 | .8615 |
| Audit only | 50.83 | 3.82 | 3.61 | 3.85 | .8471 |
| Minimum linked count | 30.70 | 1.31 | 0.98 | 1.20 | .7840 |
| Total missing links | 30.09 | 2.69 | 2.86 | 2.85 | .8019 |
| Joint, 25 checks | 19.30 | 0.12 | 3.05 | 3.08 | .6943 |
| Audit only, 25 checks | 14.48 | 3.23 | 2.80 | 2.84 | .6879 |

The same observed data enter both members of each pair for every count-only policy. Their paired scores coincide exactly, giving AUC 0.5 by construction. These include raw and smoothed low ratios, the v0.2 Poisson scan, a scan rescaled by a broad Gaussian neighbourhood, variance-inflated deficits, Gamma rate probabilities, maximum finite component lifetime and a Bayesian patch score. The local scan is a heuristic adjustment, not a full spatial covariance model. Discreteness made the raw strict cutoff vacuous. See results.txt for all counts. Scores with different evidence or calibration budgets are secondary diagnostics.

| Family | Joint hits / 5,000 | Audit hits / 5,000 | Gain in points |
|---|---:|---:|---:|
| Disk | 3091 | 2822 | +5.38 |
| Edge | 3394 | 2820 | +11.48 |
| Crescent | 1098 | 1145 | −0.94 |
| Winding | 2206 | 2261 | −1.10 |
| Irregular | 3055 | 2798 | +5.14 |
| Sparse | 3024 | 2784 | +4.80 |
| Correlated | 2865 | 2844 | +0.42 |
| Moving | 3088 | 2856 | +4.64 |

The largest gain occurred at edges. Rectangular patch assumptions may be poorly matched to narrow curves. The moving stratum uses the final period only. This study does not establish temporal tracking, correct localisation or latent incidence recovery. It does not establish an advantage for topology.

## What breaks

Changing the clean match probability to 0.90 while holding reports and cutoffs fixed raises joint false alarms to 21.47%, 29.87% and 29.84% on ordinary, stressed and mimic controls. Audit-only rates reach 42.56%, 42.22% and 42.21%. This is a linkage-quality shift in controls. Its effect on affected-map detection was not estimated. A degraded register can imitate suppression. A field study needs independent quality controls, documented sampling and the option to withhold a decision when linkage cannot be validated.

## Model and derivation

Each tile has reported count $`Y`$ and proxy exposure $`E`$. A map-wide factor $`G`$ and independent tile proxy corrections $`U`$ have mean-one lognormal priors with log standard deviations .18 and .16. A latent tile intensity multiplier $`R`$ has $`\operatorname{Gamma}(\text{shape}=16,\text{rate}=16)`$ prior. Conditional on these, $`Y`$ is Poisson with mean $`EUGRd`$. The implied latent incidence mean divides the baseline by .95. The multiplier $`d`$ equals one outside the patch. Inside the patch $`d=q`$, so genuine incidence reduction applies $`q`$ to latent incidence while suppression applies $`q`$ to reporting. The two mechanisms therefore share a count likelihood. Spatial dependence comes from the common factor and contiguous patch, not a continuous Gaussian process.

For $`v=EUGd`$, integrating out $`R`$ gives a negative binomial likelihood proportional to $`\frac{v^Y}{(16+v)^{16+Y}}`$. Constants depending only on $`Y`$ cancel. Integrate $`U`$ independently within each tile, multiply across tiles conditional on $`G`$, then integrate $`G`$. Each map uses a uniform prior over 41 patches (25 individual tiles and 16 adjacent squares of four tiles) and three reductions (.40,.65,.85). True depression shapes, exposure noise and spatial fields differ from this simplified prior.

Write $`C_j`$ for the count likelihood under candidate $`j`$ divided by baseline count likelihood, and $`A_j`$ for the corresponding ratio of binomial verification likelihoods against .95. Conditional independence of the channels given a candidate gives

```math
\mathrm{LR}_{\mathrm{joint}}=\frac{\overline{CA}}{0.5+0.5\overline C},
```

```math
\mathrm{LR}_{\mathrm{verification}}=\overline A.
```

A bar means the average across candidates. The joint score averages products of two pieces of evidence for the same candidate. The second score uses verification alone.

The clean working model is equally likely to have no patch or a genuine low-incidence patch. The alternative assigns one suppression patch. Neither fully describes the two-depression generator. Integrating over model candidates produces log likelihood ratios, not calibrated posterior probabilities of a real reporting failure.

A useful identity is $`\mathrm{LR}_{\mathrm{joint}}=\frac{2\overline C}{1+\overline C}\sum_j w_j A_j,\quad w_j=\frac{C_j}{\sum_k C_k}`$. Counts both change the baseline factor and reweight which verification patterns matter. The improvement cannot isolate these two mechanisms. Test a pure reweighting ablation on new seeds before attributing the gain to spatial alignment.

## Inference and numerical checks

For each primary score take the maximum of the three calibration order statistics at rank 3,833 of 4,000. Strict greater-than alarms and per-comparison error .05/6 give 95% simultaneous calibration confidence for the two methods across three fixed null groups. Each exploratory score uses .05/36 separately. These are two separate confidence families. See the [prior derivation](../research/THEORY.md). The balanced mimic sample contains 500 independent draws per family. For its pooled 95th percentile the number strictly below is Poisson-binomial with mean at most 3,800. Its upper tail at the selected rank is bounded by the binomial tail at $`p=0.95`$ since rank minus one exceeds that mean ([Tang and Tang, Theorem 2.1](https://doi.org/10.1214/22-STS852)). This covers the equal mixture, not each possible subgroup or arbitrary shifts.

For affected maps subtract the two binary alarms within each map. The SE is $`\frac18\sqrt{\sum_{j=1}^{8}s_j^2/5000}`$. Here $`s_j^2`$ is the sample variance of the paired differences in family $`j`$. The reported interval adds and subtracts 1.96 SE conditional on fixed cutoffs. Different error rates within the allowed constraints mean this is a comparison of calibrated policies, not exactly identical realised false-alarm rates. A post hoc bootstrap resampled 1,000 paired calibration datasets within strata, holding evaluation fixed. The central 95% range was +1.22 to +5.59 points. It is a sensitivity analysis, not a joint confidence interval. Dropping any one family left a gain of 2.62 to 4.42 points.

Seven-point Gauss–Hermite integration was locked. On the first 50 evaluation records per family (400 affected and 100 ordinary/stressed clean combined), comparing seven to 61 nodes changed 2 of 500 decisions at the original cutoff. The maximum absolute log-score change was .6953. At 31 nodes no decision changed on that subset. The 61-node reference is itself approximate. Results apply to the seven-node implementation. Full higher-order recalibration and replication remain outstanding.

## Reproduce from the parent python directory

Use Python 3.12 with requirements.txt. Set OPENBLAS_NUM_THREADS=1 and OMP_NUM_THREADS=1 before running Python. No additional packages are needed.

    python -m unittest discover -v
    python -m phase3c.verify
    python -m phase3c.run
    python -m phase3c.analyze
    python -m phase3c.sensitivity
    python -m phase3c.robustness

The first two commands work without computed arrays. The third uses six workers and writes local .npy score caches. Analysis regenerates decisions.bin. Compare stdout with results.txt, quadrature.txt and robustness.txt. The decision file stores 160,000 rows of two bytes each, little bit order. Columns follow results.txt, then two unused zero bits. Row blocks are affected, ordinary, stressed, mimic, degraded ordinary, degraded stressed, degraded mimic. Affected and mimic blocks share the displayed family order and 5,000 zero-based replicate indices per family. Clean blocks use 10,000 each. SHA-256 is 929dd4399f9fad350086fa3e4902aefadfbfc53a001032a6e5df3a0183842e74. Source and decision archive are sufficient to regenerate scores. No private data are included.
