# What can three imperfect registries establish about a spatial enclosure?

This is a constructed identifiability analysis. The statistical building blocks are established. Priority for the combination of spatial selection sensitivity and a marked-cell decision remains unverified.

## 1. A shared blind spot survives arbitrary list overlap

Let the cell's true event count be Poisson with mean $`\lambda`$. Each event independently passes a common gate with probability $`g`$. A closed gate hides the event from all $`K`$ registers. With the gate open, each register independently captures the event with probability $`1/2`$. By Poisson splitting, the count for each nonempty linked history has mean $`\lambda g/2^K`$. The probability that every register misses an event is

```math
p=(1-g)+g\,2^{-K}=1-g(1-2^{-K}).
```

The first term counts events stopped at the gate. The second counts those that pass the gate but escape all registers. The model assumes perfect linkage, no false positives and positive visibility before the gate is drawn.

Fix the expected total visible count $`V`$. For any $`p\in[2^{-K},1)`$, take

```math
\lambda=\frac{V}{1-p},\qquad g=\frac{1-p}{1-2^{-K}}.
```

Each nonempty history has mean $`V/(2^K-1)`$ regardless of $`p`$. With $`K=3`$ and $`V=280`$, the low world has $`\lambda=320`$ and $`g=1`$, leaving 40 expected misses. The high world has $`\lambda=560`$ and $`g=4/7`$, leaving 280 expected misses. Both produce seven visible means of 40. More registers reduce misses after the gate opens, but the overall miss probability approaches $`1-g`$.

The no-three-way-interaction model estimates the unobserved count from the seven visible histories by

```math
m_{000}=\frac{m_{001}m_{010}m_{100}m_{111}}{m_{011}m_{101}m_{110}}.
```

A digit of one indicates capture by that register. At the population means above the estimate is 40 in both worlds. The high world violates the model restriction. In finite samples we add 0.5 to all seven visible counts. Model selection using only these histories cannot distinguish the worlds.

## 2. When an audit also selects on visibility

An audit independently draws true events from a separate frame, conditional on being included. It records whether all three registers missed the event. Let $`r>0`$ be inclusion probability for a missed event divided by inclusion probability for a visible event. Conditional on a fixed audit sample size, the success probability is

```math
q=\frac{rp}{1-p+rp},\qquad p=\frac{q}{q+r(1-q)}.
```

The first fraction predicts what a biased audit will see. The second works backwards from the observed audit rate $`q`$ when the relative inclusion rate $`r`$ is known.

At $`p=1/8,\ r=1`$ and $`p=1/2,\ r=1/7`$, both $`q`$ values equal 1/8. Accordingly the full linked histories and audit counts have identical joint laws in these two cases for every sample size. Assume independent audit draws with replacement, independent of the observed history draws given parameters. We do not observe the audit frame size or invitations. Additional observations of that kind could change the result.

Apply the substitution on a square rim and leave the rest low. The resulting map has an enclosed low centre. An all-low map does not. Conditional likelihoods are identical. Under an equal prior over these two worlds the error of any always-answer classifier is 1/2. More generally, with any data-dependent abstention the expected wrong-answer probability is half the answer probability, because conditioning on the observed data leaves the prior unchanged. Under the five-shape mixture with hidden selection, the enclosure prior is 2/5. Every rule has error at least 0.4 times its answer rate. The 40% result in this study reflects that chosen mixture. It is not a universal constant.

A Bayesian mixture of these fixed worlds with prior weight $`w`$ on the high world has posterior weight $`w`$ and expected missing fraction $`(1+3w)/8`$ on the rim. This is an exact sensitivity calculation, not inference from a fitted hierarchical model. Differential audit bias can be ruled out by design or external evidence, never by the identical data alone.

## 3. Exact enclosure decision within a rectangular uncertainty set

For each site construct a two-sided exact binomial interval $`[a,b]`$ for $`q`$, with each tail allocated 0.025/49. Bonferroni gives at least 95% simultaneous coverage across cells under the within-cell sampling model. With $`r`$ in $`[\ell,h]`$, invert $`(a,h)`$ and $`(b,\ell)`$ to obtain the lower and upper limits for $`p`$. This inverts over all $`p`$ in $`[0,1]`$, conservatively relaxing the gate-specific lower bound. No cross-cell independence is needed for the union bound. The per-cell binomial model and correct $`r`$ limits are essential.

Call a cell high if $`p>\tau`$ with $`\tau=0.30`$. An enclosure requires the centre to be low and every four-neighbour route from the centre to the boundary to meet at least one high cell. This is a marked connectivity query. It does not count arbitrary holes. Holding the centre low, raising any other $`p`$ cannot destroy an enclosure. Raising the centre above $`\tau`$ destroys it. Evaluate the least favourable map using the upper bound at centre and lower bounds elsewhere, then the most favourable map by reversing these choices. Both are feasible corners. Agreement certifies the answer, disagreement witnesses ambiguity. Under simultaneous coverage a definitive answer must be correct. The 5% bound is unconditional over maps, not conditional on having answered. Sharpness here is relative to the rectangular set, not a claim of shortest statistical intervals.

## 4. How selection bias changes the spatial answer

For a site with observed probability $`q`$, set $`T(q)=\frac{q(1-\tau)}{\tau(1-q)}`$, with $`T(1)=\infty`$. A site is high exactly when $`r<T(q)`$. Define the barrier of a field $`w`$ as the minimum, over paths from centre to edge, of the largest weight encountered after leaving the centre. Simple paths suffice. The algorithm relaxes each neighbour by taking the maximum of current cost and neighbour weight. This cost cannot decrease along a path. Thus when the least tentative node is removed from the priority queue its value is final, by the usual shortest-path cut argument. The first boundary vertex yields an escape witness.

Let $`A=T(a),\ B=T(b)`$ applied cellwise and let $`c`$ denote the centre. With independent site-specific choices $`r_i`$ in $`[\ell,h]`$, enclosure is

* **Forced** if and only if $`B_c\leq \ell`$ and $`\operatorname{barrier}(A)>h`$.
* **Possible** if and only if $`A_c\leq h`$ and $`\operatorname{barrier}(B)>\ell`$.

“Forced” means every allowed choice keeps the centre low and blocks every escape route. “Possible” requires just one allowed choice that does both. The barrier is the easiest route’s hardest step.

For a single shared $`r`$, the forced condition is unchanged. Possibility requires $`A_c\leq h`$ and $`\operatorname{barrier}(B)>\max(\ell,A_c)`$. Indeed the smallest permissible common ratio keeping the centre low is $`\max(\ell,A_c)`$, and increasing it only opens further escape paths. These are necessary and sufficient by choosing the corresponding interval endpoints. The proof uses the strict cutoff, so equality permits travel.

At exact $`q=1/8`$ everywhere $`T=1/3`$ everywhere. A common unknown $`r`$ anywhere in $`[1/7,1]`$ cannot create enclosure: the entire field crosses the threshold together. Allowing $`r`$ to vary spatially over that same interval permits both a ring and its absence. Under the erroneous restriction $`r\geq1/2`$, every compatible site eventually appears low. This explains why increasing sample size can eliminate abstention while preserving systematic errors. Shared selection must be justified independently. The numerical example concerns population $`q`$, not estimated frequencies.

## 5. Recovery requires a different source of evidence

A separate unbiased audit of true events at a prespecified site where the two worlds disagree yields $`X\sim\operatorname{Bin}(n,p)`$. Compare only $`p=1/8\text{ to }p=1/2`$. The likelihood ratio increases with $`X`$. Enumerate deterministic upper-tail rules and choose the smallest $`n`$ giving a null tail $`\leq 0.05`$ and power $`\geq 0.95`$. With 16 draws, five or more misses trigger the test. Exact size is 0.040662 and power 0.961594. At 49 sites, Bonferroni gives 30 draws per site with trigger 11 for the same per-site power and family-wise size control. This does not guarantee 95% reconstruction of a whole ring, or apply near $`\tau`$. The analysis is exploratory and assumes unbiased independent draws and error-free linkage.
