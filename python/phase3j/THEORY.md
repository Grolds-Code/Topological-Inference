# What evidence identifies an enclosure?

Let $`p_i`$ be the true event probability and $`q_i`$ the probability in routine records at site $`i`$, both strictly between zero and one. A log-odds correction $`b_i`$ relates them by

```math
\operatorname{logit}(p_i)=\operatorname{logit}(q_i)+b_i,
\qquad \operatorname{logit}(x)=\log\frac{x}{1-x}.
```

A positive correction raises the estimated odds. A site is high if $`p_i>0.30`$. The target is a low centre with no four-neighbour low path to the boundary. Write $`t=\operatorname{logit}(0.30)`$.

## Exact identification when bias is constant

For a known routine map let $`f=\operatorname{logit}(q)`$, $`c`$ the centre, $`a=f(c)`$, and $`d`$ the minimum over escape paths of their maximum $`f`$. These are endpoints of the [marked relative homology interval](../phase3h/THEORY.md). Under $`b_i=b`$ the map is enclosed exactly when

```math
t-d<b\leq t-a.
```

The correction must be large enough to block the easiest escape and small enough to leave the centre low. Equality is allowed only at the upper end.

Indeed, the centre is low when $`a+b\leq t`$. An escape exists when $`d+b\leq t`$. The open and closed endpoints matter. For an admissible set of shifts, no external measurement is needed if the set is wholly inside this window or disjoint from it. If it meets both the window and its complement, routine data alone do not identify the label. Two compatible shifts give the same observation law. One exact representative site rate anywhere then suffices, since $`b=\operatorname{logit}(p_i)-f(i)`$. This is a count of perfectly measured sites, not a claim that one record suffices.

Example: take a square rim with observed probabilities .16 on the rim and .025 elsewhere. The window is approximately $`(0.811,2.816]`$. With $`b=0`$ all sites are low. With $`b=\log 7`$ the rim is high and the rest low. Routine observations can be coupled identically. For a routine-only rule under equal prior weights, $`\Pr(\text{wrong})=\Pr(\text{answer})/2`$ on this pair. The follow-up uses the same construction for irregular shapes.

## Spatially varying corrections

Suppose adjacent shifts differ by at most $`L`$ and exact shifts are known at anchor sites $`A`$. With graph distance $`D`$, every feasible extension lies between

```math
\ell(i)=\max_{j\in A}\bigl[b_j-LD(i,j)\bigr],
```

```math
u(i)=\min_{j\in A}\bigl[b_j+LD(i,j)\bigr].
```

Each measured anchor allows a wider range as the distance grows. Keep the strongest lower limit and the strongest upper limit from all anchors. The correction at $`i`$ must lie between these two values.

For compatible anchors the two envelopes are themselves feasible by the triangle inequality. The enclosure property reverses direction at the centre. If the centre is known low, applying the property to both envelopes gives an exact identification check because the property is increasing in all remaining rates. More generally, allowing uncertain centre and anchors, our interval implementation deliberately discards dependence and is sufficient but potentially conservative.

**One anchor can fail even with infinite data.** Take a 9×9 low map with a square high ring of radius two, and the same map with one axial barrier site removed. Assign $`p=0.125`$ at lows and .50 at highs, and corrections 0 and log 7 respectively. Both give $`q=0.125`$ everywhere. Their exact centre rate is identical. The labels disagree. Any set of anchors excluding that changed site likewise fails on this pair. The example obeys $`L=\log 7`$.

## Exact certificate size without spatial restrictions

Allow any real correction per site. For any interior $`q`$, either label is possible independently at every unmeasured site. On an odd square of side at least three, the minimum number of **exactly labelled sites** sufficient to force the true decision, given oracle knowledge of where to measure, is as follows.

- **High centre:** one, since its label alone excludes the target and zero labels permit both outcomes.
- **Low centre and escape:** the shortest low path length in edges. Verify every site on the path except the centre. Either centre state now excludes the target. Conversely, if the verified lows outside the centre do not give such a path, choose the centre low and all remaining unverified sites high. That completion encloses the centre.
- **Enclosed centre:** one plus the smallest separating set of high sites. The centre must be verified low, since a high centre reverses the answer. Unless verified highs separate it from the edge, setting every unverified site low gives an escape. A separator plus the centre is sufficient.

[Implementation](identification.py) uses a vertex-split network with high vertices of capacity one and all other capacities above the total number of sites. The maximum flow equals the minimum high separator size. This is certificate complexity. An adaptive search with no oracle can require additional sites. The [examples](oracle.txt) give 13 for a radius-two rim, four after opening it, five for two nested rims and one for a solid centre.

Our initial count for escape included the centre. Exhaustive enumeration refuted that count. The corrected implementation is checked against every consistent completion of every audit subset on all 512 binary 3×3 grids. The [separate experiment](PATH_CHECK.md) changes only this redundant check. Previous experiments retain their original, sufficient certificates.

## Finite data and selection

Use simultaneous exact binomial intervals for all routine $`q`$ at family error .025. Select anchors from these observations. Conditional on routine data, independently sample the selected sites under the representative design, forming simultaneous intervals for $`p`$ at family error .025. By a union bound both families cover with probability at least .95. Dependence across sites is permitted if the required within-site binomial laws hold. For each anchor subtract the upper routine logit from the lower external logit for a lower correction bound, reversing endpoints for the upper. Propagate endpoints by distance, transform back to probability and intersect the direct anchor bounds. Incompatible bounds lead to abstention.

On coverage and a valid drift constraint the true map lies in the resulting rectangle. The [corner rule](../phase3d/bounds.py) accounts for the centre's reversed role. Agreement at both extremes forces the answer. Thus the wrong-answer probability per map is at most .05 for a fixed policy and fixed budget. This is neither an error bound conditional on answering nor permission to choose $`L`$ or stop at the most favourable budget after looking. If external observations share the bias, the conditional sampling model fails. If $`L`$ is unknown, report sensitivity or abstain. Absence of conflict cannot validate $`L`$.

Related work includes [Fithian et al. on combining biased and systematic sampling](https://arxiv.org/abs/1403.7274) and [Aronow and Lee on partial identification with bounded selection probabilities](https://doi.org/10.1093/biomet/ass064). The results above specialise elementary arguments to this marked graph target. Priority has not been established.
