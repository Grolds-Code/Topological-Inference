# What does optimal placement mean here?

The routine source proposes a high or low label per vertex of an odd square grid of side at least three. True high means $`p>0.30`$. The target is a low centre without a four-neighbour low path to the edge. A certificate is a set of signed site statements forcing the answer for every completion of the remaining labels. The proposed map can be wrong. We certify only with independent representative evidence.

## Minimum number of proposed sites

For any permitted set A, we seek a certificate consistent with our proposal using only sites in A. We may know the whole *proposed* grid. No true rates are supplied to the planner.

1. If the proposed centre is high and available, verifying it takes one site, which is minimal.
2. Otherwise look for a path from the centre to the edge on which every vertex **after the centre** is available and proposed low. Verify just those vertices. A high centre already rules out enclosure, and a low centre escapes. Breadth-first search minimises the number checked. Necessity follows because in the absence of such a path, making the centre low and all unverified noncentral vertices high would yield enclosure. A high centre unavailable to the plan cannot be treated as known.
3. Enclosure requires a verified low centre. The verified high sites must separate it from the edge, since setting all other vertices low would give an escape. Conversely any such separator plus the low centre suffices. Build an input and output node for every site. Their joining edge has capacity one for a proposed high site in A, otherwise |$`V`$|+1. Give directed neighbour arcs and all boundary connections to the sink capacity |$`V`$|+1. The source is the input of the centre. A finite site separator costs at most |$`V`$|. A smaller-than-infinite minimum cut therefore cuts only eligible unit edges. Extract it as the split vertices crossing the reachable side of the final residual graph. This gives a minimum-cardinality certificate after adding the centre.
4. If neither answer is certifiable in A, abstain. A location cap smaller than this minimum prevents verification of any certificate consistent with these labels. A different proposal or a structural model could change that conclusion.

This specialises the [Phase 3J information argument](../phase3j/THEORY.md) into a constructive planner. It optimises site count, without optimising travel, event cost, probability of success or search under unknown truth. For the unrestricted comparison the minimum cut may choose sites outside the original frontier. A minimum cut need not be unique.

### Pruning can tie or lose

Deleting individually redundant sites yields an inclusion-minimal frontier. It may miss a smaller separator. One adversarial 7×7 case found after exploration has high sites at zero-based row-major indices

    2 8 10 15 17 18 19 22 25 27 29 34 37 38 39 41 47

All other sites are low. Pruning as specified in the follow-up needs 17 sites including the centre. The planner uses 16. This is a regression case, not a prevalence estimate. All 2,000 fresh follow-up maps gave identical sizes, decisions and costs for the two methods.

## Why an adaptive correction can be tested safely

Within each frozen attempt use [Phase 3I evidence](../phase3i/THEORY.md) for every direction. At a falsely signed site, each mixture component is a nonnegative supermartingale under the conditional mean assumption. Its initial value is one. For the mixture the probability of ever crossing $`h`$ before the cap is at most 1/h. A false spatial claim contains at least one false statement. Conditional on history, choose any such statement mathematically. Requiring every statement to pass bounds the probability of accepting this false claim by 1/h.

A one-shot plan uses $`h=20`$. The adaptive rule discards a proposal when evidence for the contrary direction reaches 6 before acceptance. It flips the implicated label, replans, and starts every test from unit wealth with fresh events. A contrary crossing never directly authorises a decision. Its threshold controls a search heuristic. At most three attempts each have conditional false-confirmation probability at most $`1/60`$. By a union bound the chance of any wrong decision per map is at most $`3/60`$. The union of visited sites and total events are charged across attempts, including rejected attempts. No observations are recycled as evidence.

The proof requires valid conditional event means given past information, including the routine data. Unknown bias in routine observations is allowed. Shared bias in the confirmation stream invalidates the inference. Neither the guarantee nor zero observed errors imply a 5% bound among answered cases.

## A limit on locating a hidden opening

Suppose $`m`$ possible single-site openings produce identical routine records and differ from the closed world only at their respective site. Couple each open world to the closed world with identical policy randomness and representative outcomes outside the changed site. Decisions can diverge only if that site is visited. For a uniformly chosen opening,

```math
\Pr_{\mathrm{open}}(\text{correct absence})\leq\Pr_{\mathrm{closed}}(\text{wrong absence})+\min\left(1,\frac{K}{m}\right).
```

The cap $`K`$ is the number of distinct sites the policy may visit. With $`m`$ equally likely hidden openings, the policy can cover at most a fraction $`K/m`$ of them, capped at one. Indeed the mean probability of touching the changed site under the closed policy is the expected fraction of the $`m`$ possible sites it visits. This applies even to adaptive placement. It is vacuous at $`K=14`$ for the 12 possible openings in our pair test. At $`K=8`$ with a 5% closed-world error budget it limits mean open-world recovery to about 71.7%. The bound assumes nothing else differs between the worlds and is separate from the observed paired success statistic.
