# A sequential test of one spatial claim

## Design

Condition on the true map and all scouting data. Freeze one sufficient [certificate](../phase3f/README.md) before confirmation. It is a high centre, a path of low sites to the boundary, or a low centre plus a separating set of high sites. Only the observations in the new verification stream can turn a proposed statement into a confirmed one. Any failed site leaves the whole claim unresolved. We never switch the sign, alter the certificate or try a second path.

Write $`t=0.30`$. A confirmation unit $`Z`$ is in $`[0,1]`$. It is one binary event or the average of ten binary events in a new cluster. At the site being checked, require the conditional expectation given the full history to equal the target site rate $`p`$. For $`q`$ on the proposed side of $`t`$ define

```math
F(q,Z)=Z\frac{q}{t}+(1-Z)\frac{1-q}{1-t}.
```

```math
M(q,n)=\prod_{j=1}^{n}F(q,Z_j),
```

```math
E(n)=\frac{M(q_1,n)+M(q_2,n)}{2}.
```

Each observation supplies a multiplier $`F`$. Multiply these within each proposed rate to get its accumulated evidence $`M`$. Then average the two evidence scores to get $`E`$. A value of 20 is the stopping threshold, not a probability.

For high use $`(0.45,0.60)`$, for low use $`(0.10,0.20)`$. Stop checking the site the first time $`E`$ reaches 20. Each component starts with its own fixed weight. Averaging single-step factors before multiplying would give a different test.

## Error control

For a falsely proposed high site, $`p\leq t`$ and $`q>t`$. For a falsely proposed low site, $`p>t`$ and $`q<t`$. In both cases

```math
\mathbb{E}[F(q,Z)\mid\text{history}]=1+\frac{(q-t)(p-t)}{t(1-t)}\leq 1.
```

If the proposed direction is wrong, the two differences in the numerator have opposite signs or one is zero. The evidence cannot grow on average under that wrong direction.

Thus the two nonnegative products and their mixture are supermartingales under the false direction. Leave their value unchanged when a site is not sampled. Stopping at the first crossing or the finite budget gives expected stopped wealth at most one. On crossing it is at least 20, so the crossing probability is at most 1/20.

A wrong spatial proposal necessarily contains a false direction. Select one such site mathematically given the map and proposal. A wrong confirmation requires that site to cross, hence has probability at most .05. Averaging over scouting preserves this **per-map** bound. No simultaneous accuracy for individual labels, guarantee among answered maps or control across repeated deployments follows. The result does not require independence within a block. It does require an appropriate conditional mean for each new block. Unequal informative cluster sizes can change the estimand.

[Boundary calculation](checks.py) propagates surviving binomial probability mass at $`p=0.30`$ through each stopping time up to 1,960. It gives crossing probabilities 0.046478 for low and 0.039954 for high, up to floating point error. For the low proposal this is a limiting boundary calculation. We also enumerate all binary sequences of length 11 in tests.

## What is optimal under this restriction?

Fix the proposal, the test at each site and a potential outcome sequence indexed by local draw number at every site. Suppose observations are not shared across sites, each unit has a known fixed site-specific cost and reordering does not change these sequences. Let $`H(i)`$ be the first crossing time for site $`i`$ with per-unit cost $`c_i`$, infinite if none. A positive confirmation of the proposed claim requires total cost at least $`\sum_i c_i H(i)`$. No interleaving can reduce a local prefix required by its fixed test. Serving one site at a time until it crosses and never revisiting it achieves that sum whenever it fits the cap. Hence this schedule confirms every feasible realisation for these fixed tests and incurs minimum verification cost on each success. It need not minimize expenditure on failures. Time trends, travel costs, shared observations or choosing among certificates change the problem.

This narrow result cannot establish optimal scouting, choice of tests, universal efficiency or clinical utility. For binary observations the expected log growth per unit for one component is $`D(p\Vert t)-D(p\Vert q)`$, where $`D`$ denotes Bernoulli relative entropy. The mixture loses at most $`\log 2`$ in realised log wealth against its better component. Near $`t`$ both components can have negative expected log growth. A fixed pair has no general power guarantee.

## Empirical context

For the first 50 enclosed primary maps, the earlier [weighted separator bound](../phase3h/THEORY.md) averaged 258.91 observations. Realised total sampling averaged 959.94, with 45 enclosures recovered. The ratio of means is 3.71. The lower bound presupposes at least .90 success on **each** map and .05 error over an expanded alternative family. One draw of a study per map and 45/50 aggregate recovery cannot verify those assumptions. This ratio is descriptive and supplies no approximation factor. See [row-level values](information.csv).

The design uses established [bounded-mean betting](https://doi.org/10.1093/jrsssb/qkad009). Related questions include [thresholding bandits](https://proceedings.mlr.press/v48/locatelli16.html) and [combinatorial pure exploration](https://proceedings.mlr.press/v65/chen17a.html). These are methodological precedents. The experiment tests a particular integration with marked connectivity and does not establish novelty priority.
