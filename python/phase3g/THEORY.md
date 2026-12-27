# How many representative observations can an enclosure require?

## A necessary condition from opening paths

Consider a finite four-neighbour grid with low and high Bernoulli probabilities $`L`$ and $`H`$ separated by 0.30. Fix an enclosed map $`M`$. Routine data have exactly the same joint law under all maps considered and are independent of fresh sampling. An algorithm may adaptively select sites using its observations, randomise and abstain. Assume a bounded total number of independent representative draws. Let $`N(i)`$ include **both** scouting and confirmation.

Take any centre-to-edge path $`P`$. Let $`S(P)`$ contain its high sites. Lowering just these to $`L`$ produces an open map $`M'`$. Assume the algorithm confirms enclosure with probability at least $`s`$ on $`M`$, and falsely confirms enclosure with probability at most $`e`$ on every such $`M'`$, where $`0<e<s<1`$.

```math
d(a,b)=a\log\frac{a}{b}+(1-a)\log\frac{1-a}{1-b}.
```

This measures how much a binary observation with rate $`a`$ distinguishes that rate from $`b`$. For every path $`P`$,

```math
\sum_{i\in S(P)}\mathbb{E}_M[N(i)]\geq\frac{d(s,e)}{d(H,L)}.
```

The left side counts expected observations on the high sites of this path. A smaller difference between the high and low rates makes each observation less informative, increasing the number required.

**Proof.** Pad after stopping with deterministic null observations. By the chain rule for relative entropy, the divergence of the transcript laws is the expected sum of the conditional divergences. Given the same history the policy uses the same randomisation under both laws. Routine data and unchanged sites contribute zero. Each observation at a changed site contributes $`d(H,L)`$. Mapping the transcript to the indicator of confirming enclosure can only decrease divergence. Its two probabilities are at least $`s`$ and at most $`e`$ respectively, giving the stated bound by monotonicity. This specialises the adaptive change-of-measure argument of [Kaufmann, Cappé and Garivier, Lemma 1](https://jmlr.org/papers/volume17/kaufman16a/kaufman16a.pdf).

**Geometry matters.** Any family of paths with pairwise disjoint high-site sets gives additive lower bounds, even when low parts overlap. More generally give each path a nonnegative weight so that the total weight through any high site is at most one. Multiply each inequality by its weight and sum. The total expected number of fresh draws is at least the total weight times $`\frac{d(s,e)}{d(H,L)}`$. This gives a way to assess other geometries without assuming every barrier site is pivotal.

## A concrete budget obstruction

Place a one-site-thick square high rim at Chebyshev distance two around the low centre, with all other sites low. Each of its 12 noncorner sites can independently open an escape path. The four corners cannot do so alone. A regression test checks all 16 flips. Set $`s=0.90`$ and $`e=0.05`$.

| $`L`$ and $`H`$ | Necessary mean draws per pivotal high | Necessary integer budget for 12 | Sufficient uniform budget on 81 sites |
|---|---:|---:|---:|
| 0.125 and 0.50 | 5.749 | 69 | 4,698 |
| 0.28 and 0.32 | 615.227 | 7,383 | 443,880 |

The integer ceiling applies to a deterministic budget cap. The expected-cost inequality itself uses unrounded values. At close rates **1,960 draws cannot meet these two uniform requirements** on the rim and its one-site alternatives. This does not bound average performance under a particular random generator, explain every abstention or show that 7,383 suffices. The experiment's primary criterion did not require 90% recovery.

For the sufficient construction assume the two rates are known. Independently sample every site $`n`$ times, classify by positive log likelihood ratio and compute the resulting topology. An error in topology requires some label error. The union bound is 81 times the larger exact binomial classification tail. At $`n=58`$ with high cutoff 17, or $`n=5{,}480`$ with cutoff 1,643 respectively, this is below 0.05. See [calculation](bounds.py) and [values](bounds.txt). These are deliberately conservative upper bounds. If all channels have identical laws under $`M`$ and $`M'`$, transcript divergence is zero and $`s>e`$ is impossible at any budget.

## Relationship to prior work

- [Fithian et al.](https://arxiv.org/abs/1403.7274) combine survey and opportunistic species data to address sampling bias. Here representativeness is assumed for particular channels and deliberately removed in stress tests.
- [Gotovos et al.](https://mlanthology.org/ijcai/2013/gotovos2013ijcai-active/) study active estimation of threshold sets with Gaussian processes. Our uncertainty comparator uses independent site likelihoods and does not implement their GP procedure.
- [Dasarathy et al.](https://proceedings.mlr.press/v40/Dasarathy15.html) use graph paths for active label learning. We explore from a marked centre with stochastic observations and require independent confirmation of one property.
- [Balakrishnan et al.](https://proceedings.mlr.press/v22/balakrishnan12a.html) analyse homology inference for sampled manifolds. Their sampling assumptions and target differ from this finite-grid decision. Their rates cannot simply be substituted here.

This targeted review motivates the design. It does not establish that these bounds or search policies are new.
