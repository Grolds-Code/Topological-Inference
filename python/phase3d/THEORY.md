# What can three imperfect registries establish about a spatial enclosure?

This is a constructed identifiability analysis. The statistical building blocks are established. Priority for the combination of spatial selection sensitivity and a marked-cell decision remains unverified.

## 1. A shared blind spot survives arbitrary list overlap

In a cell let events follow a Poisson law of mean λ. Independently for each event a common gate opens with probability g. If closed, all K registers miss the event. If open, each register captures independently with probability 1/2. Poisson splitting gives independent counts of mean λg/2^K for every nonempty linked history. The all-missed probability is p=1−g(1−2^(−K)). This model allows perfect linkage, no false positives and positive visibility for every event before its gate is drawn.

Fix the expected total visible count V. For any p in [2^(−K),1), take λ=V/(1−p) and g=(1−p)/(1−2^(−K)). All visible histories have mean V/(2^K−1) regardless of p. For K=3 and V=280 the low world has λ=320, g=1 and 40 expected missed events. The high world has λ=560, g=4/7 and 280 expected missed events. All seven visible means are 40. Even exact overlap measurements fail to distinguish these cases. If K increases while the common exclusion gate is unchanged, conditional misses among visible events shrink, but the overall missing probability converges to 1−g.

The no-three-way-interaction estimate solves m000 = m001 m010 m100 m111 /(m011 m101 m110). It returns 40 at these population means. The high world violates its identifying restriction. In finite samples we add 0.5 to all seven visible counts. No model-selection statistic based only on those histories can distinguish the two parameterisations.

## 2. When an audit also selects on visibility

An audit independently draws true events from a separate frame, conditional on being included. It records whether all three registers missed the event. Let r>0 be inclusion probability for a missed event divided by inclusion probability for a visible event. Conditional on a fixed audit sample size, the success probability is

    q = rp / (1−p+rp),    p = q / (q+r(1−q)).

At p=1/8, r=1 and p=1/2, r=1/7, both q values equal 1/8. Accordingly the full linked histories and audit counts have identical joint laws in these two cases for every sample size. Assume independent audit draws with replacement, independent of the observed history draws given parameters. We do not observe the audit frame size or invitations. Additional observations of that kind could change the result.

Apply the substitution on a square rim and leave the rest low. The resulting map has an enclosed low centre. An all-low map does not. Conditional likelihoods are identical. Under an equal prior over these two worlds the error of any always-answer classifier is 1/2. More generally, with any data-dependent abstention the expected wrong-answer probability is half the answer probability, because conditioning on the observed data leaves the prior unchanged. Under the five-shape mixture with hidden selection, the enclosure prior is 2/5. Every rule has error at least 0.4 times its answer rate. The 40% result in this study reflects that chosen mixture. It is not a universal constant.

A Bayesian mixture of these fixed worlds with prior weight w on the high world has posterior weight w and expected missing fraction 1/8 + 3w/8 on the rim. This is an exact sensitivity calculation, not inference from a fitted hierarchical model. Differential audit bias can be ruled out by design or external evidence, never by the identical data alone.

## 3. Exact enclosure decision within a rectangular uncertainty set

For each site construct a two-sided exact binomial interval [a,b] for q, with each tail allocated 0.025/49. Bonferroni gives at least 95% simultaneous coverage across cells under the within-cell sampling model. With r in [l,h], invert (a,h) and (b,l) to obtain the lower and upper limits for p. This inverts over all p in [0,1], conservatively relaxing the gate-specific lower bound. No cross-cell independence is needed for the union bound. The per-cell binomial model and correct r limits are essential.

Call a cell high if p>τ with τ=0.30. An enclosure requires the centre to be low and every four-neighbour route from the centre to the boundary to meet at least one high cell. This is a marked connectivity query. It does not count arbitrary holes. Holding the centre low, raising any other p cannot destroy an enclosure. Raising the centre above τ destroys it. Evaluate the least favourable map using the upper bound at centre and lower bounds elsewhere, then the most favourable map by reversing these choices. Both are feasible corners. Agreement certifies the answer, disagreement witnesses ambiguity. Under simultaneous coverage a definitive answer must be correct. The 5% bound is unconditional over maps, not conditional on having answered. Sharpness here is relative to the rectangular set, not a claim of shortest statistical intervals.

## 4. How selection bias changes the spatial answer

For a site with observed probability q, set T(q)=q(1−τ)/[τ(1−q)], with T(1)=∞. A site is high exactly when r<T(q). Define the barrier of a field w as the minimum, over paths from centre to edge, of the largest weight encountered after leaving the centre. Simple paths suffice. The algorithm relaxes each neighbour by taking the maximum of current cost and neighbour weight. This cost cannot decrease along a path. Thus when the least tentative node is removed from the priority queue its value is final, by the usual shortest-path cut argument. The first boundary vertex yields an escape witness.

Let A=T(a), B=T(b) applied cellwise and let c denote the centre. With independent site-specific choices r_i in [l,h], enclosure is

* forced iff B_c ≤ l and barrier(A) > h,
* possible iff A_c ≤ h and barrier(B) > l.

For a single shared r, the forced condition is unchanged. Possibility requires A_c ≤ h and barrier(B) > max(l,A_c). Indeed the smallest permissible common ratio keeping the centre low is max(l,A_c), and increasing it only opens further escape paths. These are necessary and sufficient by choosing the corresponding interval endpoints. The proof uses the strict cutoff, so equality permits travel.

At exact q=1/8 everywhere T=1/3 everywhere. A common unknown r anywhere in [1/7,1] cannot create enclosure: the entire field crosses the threshold together. Allowing r to vary spatially over that same interval permits both a ring and its absence. Under the erroneous restriction r≥1/2, every compatible site eventually appears low. This explains why increasing sample size can eliminate abstention while preserving systematic errors. Shared selection must be justified independently. The numerical example concerns population q, not estimated frequencies.

## 5. Recovery requires a different source of evidence

A separate unbiased audit of true events at a prespecified site where the two worlds disagree yields X ~ Bin(n,p). Compare only p=1/8 to p=1/2. The likelihood ratio increases with X. Enumerate deterministic upper-tail rules and choose the smallest n giving a null tail ≤0.05 and power ≥0.95. With 16 draws, five or more misses trigger the test. Exact size is 0.040662 and power 0.961594. At 49 sites, Bonferroni gives 30 draws per site with trigger 11 for the same per-site power and family-wise size control. This does not guarantee 95% reconstruction of a whole ring, or apply near τ. The analysis is exploratory and assumes unbiased independent draws and error-free linkage.
