# Decision problem, lower bound and verification

## Perfect information per visit

Let $`f`$ be the monotone Boolean function indicating escape. State ($`S`$,$`V`$) records tested cells $`S`$ and those found passable $`V`$. The least completion makes all untested cells blocked, the greatest makes all passable. Equality of $`f`$ on these two extremes is necessary and sufficient for a certificate. This gives both an exact stopping criterion and two explicit disagreeing worlds whenever continuation is required.

For each realised map $`x`$, minimise the cost of a set $`S`$ that already certifies $`f(x)`$ given its values on $`S`$. Averaging this hindsight minimum is a lower bound because each successful policy must pay for some such set. It is generally unattainable without knowing the answer in advance. Pass certificates contain a path. Block certificates interrupt every path.

With independent pass probabilities $`p`$ and positive costs $`c`$, a certified state has value zero. Otherwise

```math
V(S)=\min_{i\ \mathrm{untested}}\bigl[c_i+p_i V(S_i^+)+(1-p_i)V(S_i^-)\bigr].
```

Here $`S`$ records what we have seen. Testing site $`i`$ costs $`c_i`$ and leads to either the pass state $`S_i^+`$ or the block state $`S_i^-`$. Choose the site with the lowest expected total cost.

Conditioning on the first test proves the recurrence by induction on remaining sites. Exact enumeration uses at most $`3^n`$ partial assignments. Dense arrays in this reference implementation reserve $`4^n`$ slots. The solver is intended for small exact benchmarks.

## Two different fixed-order comparators

For prefix set $`S`$ let $`u(S)`$ be the unconditional probability its outcomes do not yet determine $`f`$. An order pays for next site $`i`$ exactly on that event. The minimum remaining unconditional contribution satisfies

```math
F(S)=\min_{i\notin S}\bigl[c_i\,u(S)+F(S\cup\lbrace i\rbrace)\bigr],\qquad F(\mathrm{all})=0.
```

Here $`S`$ records only which sites come first. The chance of still needing a test after that prefix is $`u(S)`$, so only that fraction of runs pays the next cost.

For a priority list that skips irrelevant variables replace $`u(S)`$ with the probability that $`i`$ is relevant after observing $`S`$. Relevance means there exist two compatible completions differing only at $`i`$ that produce different outcomes. Once irrelevant, a variable stays irrelevant under any further restrictions of the other cells. Its value cannot affect future relevance either. Thus skipped variables may be treated as revealed for this logical calculation without observing their values. The expectation depends only on the prefix set. The same subset recurrence optimises over all lists, including the choice to skip. This remains a restricted adaptive policy class.

Under strictly positive product probabilities and monotonicity the conditional probability of being pivotal equals the difference between conditional escape probabilities given pass versus block. In the catalogue any positive pivotal probability is at least $`0.15^7`$, safely above the $`10^{-12}`$ implementation tolerance. The pivotal heuristic maximises this difference divided by cost. The route heuristic finds the cheapest remaining minimal pass certificate, then chooses its site with smallest cost divided by block probability. Ties use code iteration order.

## Sequential tests

For iid sampled outcomes $`X`$ indicating an event absent from the registries, target pass means $`p\leq0.30`$. For $`q\in\lbrace 0.125,0.50\rbrace`$, multiply likelihood factors $`q/0.30`$ on misses and $`(1-q)/0.70`$ otherwise. The conditional expected factor equals $`1+\frac{(p-0.30)(q-0.30)}{0.30\times0.70}`$. Thus the process for $`q=0.50`$ is a nonnegative supermartingale under pass, and the $`q=0.125`$ process under block. An incorrect direction crossing 160 has probability at most 1/160 by Ville's inequality. For any fixed truth each site has exactly one wrong direction. Union over eight sites gives at most 5% unconditional map error when samples satisfy the model and visits use valid fresh streams. This also holds under adaptive site selection by pre-generating streams. It does not bound error conditional on answering. At $`p=0.30`$ the low decision is correct by convention.

For exact evaluation, propagate surviving probability mass by draw number and miss count. At each step absorb paths crossing either threshold. Sum survival before each draw for expected sample size. An unresolved site contributes no answer. For each true map propagate resulting pass and block masses through the frozen tree and weight by true map probability. This assumes independent audit streams conditional on true map. The biased test violates the link between latent $`p`$ and observed rate. Changing the order cannot restore validity.

## Research context

The setup belongs to [stochastic Boolean function evaluation](https://arxiv.org/abs/2208.03810). [Limited Query Graph Connectivity Test](https://arxiv.org/abs/2302.13036) studies a related graph problem. [Howard et al.](https://arxiv.org/abs/1808.03204) develop time-uniform bounds using nonnegative supermartingales. The recursions, stopping argument and graph formulation use established ideas. The priority comparison is an empirical decomposition for this catalogue. No priority or general approximation guarantee is claimed.

The binary-feedback result in Phase 3B concerned detecting at least one success. Here escape is a compound logical event. Multiple different unresolved histories survive the first observation, so that result does not preclude an adaptive advantage.
