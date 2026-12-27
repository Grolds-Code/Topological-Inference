# What can a visit guarantee?

These are derivations for the fixed undirected graph and unrestricted binary labels of [Phase 3P](../phase3p/THEORY.md). They concern observation design. They make no claim of priority.

## A certificate for each settled answer

Keep the initial positive starts and targets fixed. Write $`P`$ for the known open vertices and $`D`$ for the unknowns. For a given start, connectivity is monotone in the open set. A yes is certain precisely when an open path exists using $`P`$. A no is certain precisely when no path exists using $`P\cup D`$. The first condition gives a path witness. The second gives a cut consisting of known closed vertices, including any closed targets as needed. Both implications are sharp because the all-closed and all-open assignments of $`D`$ are permitted.

Revealing a value only enlarges $`P`$ or shrinks $`P\cup D`$. A settled answer never reverts and must equal the full-data answer if reported labels are correct. Thus every policy has nonnegative gain. Unknown graph structure or wrong measurements can invalidate the certificate.

## Marginal benefit and a lower bound

Let $`M`$ be the number of ambiguous starts in a schedule. At candidate $`x`$ let $`a`$ count the starts that become certainly connected when $`x`$ is open and $`b`$ count those that become certainly disconnected when $`x`$ is closed. The immediate gain is exactly $`a`$ or $`b`$. With probability $`p`$ of opening its expectation is $`pa+(1-p)b`$. For example, if opening resolves six questions and closing resolves two, a fair coin gives an average of four. The equal-weight score ranks by $`a+b`$. The four-flag ranking sums these quantities by linearity. Independence is unnecessary for that sum given fair marginal probabilities.

The guaranteed immediate reduction from one ward is the sum across flags of $`\min(a,b)`$ if all combinations of the flags are allowed. Maximising this expression gives the exact best worst-case one-visit guarantee. The expected-gain policy in the study optimises a different criterion. For a single field eliminating $`g`$ ambiguities decreases the Phase 3P randomised minimax expected error by $`g/2`$. This does not predict changes in historical error.

For any budget $`k`$ there need be no positive worst-case gain. Take one path from an open start through $`k+1`$ missing internal vertices to an open target. Respond open to each of the first $`k`$ distinct inspections. The unobserved vertex can still block the path. This applies to adaptive inspection too.

## Why greedy choice can miss the important locations

Take two parallel routes from a start to a target. Each contains two hidden vertices. Reachability is $`(a\land b)\lor(c\land d)`$. No single inspection settles anything. Inspecting $`a`$ and $`b`$ settles a yes with probability $`1/4`$ under independent fair values. The expected gain from adding $`b`$ therefore increases after selecting $`a`$. Conditional on observing a open, inspecting $`b`$ gains $`1/2`$ in expectation. Both fixed-set and adaptive diminishing returns fail.

There is no universal positive constant approximation ratio for immediate-gain greedy in this graph class. Attach $`N`$ open queried leaves to the common open start. Each leaf has the same outcome. Add two other open queried starts with independent one-hidden-vertex paths to the common target. Give each of them no other neighbours. With two inspections greedy takes both easy paths and settles two answers. Inspecting $`a`$ and $`b`$ instead settles at least $`N/4`$ in expectation. The ratio is at most $`8/N`$. This construction is for general graphs, without restrictions on geographic neighbourhoods or degree.

## Exact comparison on small fields

Let $`G(P,D)`$ denote the number settled since the initial state. A fixed subset of size $`k`$ is valued by averaging $`G`$ over the $`2^k`$ possible observations on that subset. Enumerate all subsets and compare the maximum with their uniform average.

For independent fair labels the optimal adaptive value with $`t`$ visits remaining is

```math
V(0,P,D)=G(P,D),\qquad V(t,P,\varnothing)=G(P,\varnothing).
```

With visits remaining and at least one unknown vertex, compare the two equally likely outcomes at each candidate. Choose the vertex with the largest average final gain.

```math
V(t,P,D)=\max_{x\in D}\frac{V(t-1,P,D\setminus\lbrace x\rbrace)+V(t-1,P\cup\lbrace x\rbrace,D\setminus\lbrace x\rbrace)}{2}.
```

The first term closes $`x`$ and the second opens it. In both cases $`x`$ leaves the unknown set.

Induction on the remaining budget proves optimality. The first choice partitions all outcomes and each branch can continue optimally. Replacing the maximum by the immediate-gain choice evaluates the adaptive heuristic. Any fixed sequence is an admissible decision tree, so the optimal tree weakly dominates the best fixed set in this model. The statement need not hold for any particular realised labels.

There are at most $`3^h`$ partial assignments for $`h`$ hidden vertices and at most $`h`$ choices per state. The implementation caches adaptive states and sums integer scores before dividing by $`2^k`$. For fixed subsets it enumerates $`\binom{h}{k}2^k`$ outcomes. The exact study uses one flag and at most eight hidden vertices. Four flags per visit would require a different state space and a joint model.
