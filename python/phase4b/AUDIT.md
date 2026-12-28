# How small can an impossible answer pattern be?

Internal proof audit, 28 December 2026. Based on [Phase 4B at eac6941](https://github.com/Grolds-Code/Topological-Inference/blob/eac6941e584545fd4c1e31ed0582eaab19bf5f3d/python/phase4b/THEORY.md). The search code is separate from the original classifier. This is an internal check, with no claim of external review, priority or formal verification.

**Finding.** I found no counterexample to either [Phase 4B theorem](THEORY.md) under the stated assumptions. The three forbidden shapes concern every possible labelling. They do not predict the frequency of failures under a particular labelling. The size bound below is an exploratory consequence of the proof.

## A six-site example to try by hand

Take a start $`s`$, two hidden gateways $`x,y`$, two known-open leaves $`a,b`$ and one known-open target $`t`$. The start and target each touch both gateways. Leaf $`a`$ touches only $`x`$ and leaf $`b`$ only $`y`$. There are no other edges. Query $`s,a,b`$.

| Open gateways | Starts that reach the target |
|---|---|
| Neither | $`\varnothing`$ |
| Only $`x`$ | $`\lbrace s,a\rbrace`$ |
| Only $`y`$ | $`\lbrace s,b\rbrace`$ |
| Both | $`\lbrace s,a,b\rbrace`$ |

Ask for **only the start to succeed**. To keep $`a`$ disconnected, open only $`y`$. To keep $`b`$ disconnected, open only $`x`$. To disconnect both leaves, close both gateways. All three pairs pass. No row gives the requested answer.

The two routes from $`s`$ to the same target are crucial. On a tree with one target, each possible start has a unique route. Open just its hidden vertices. Every completion in which this start succeeds must include those vertices. By monotonicity the resulting yes set is the smallest one containing that start. This proves condition 2 of Theorem 1. With two targets even a tree can fail. In the example, split $`t`$ into two separate targets, each attached to a different gateway. The table stays the same.

## Checking the logic from the ground up

Assume a finite simple undirected graph. Known-open vertices are $`P`$, hidden vertices are $`D`$, and the rest are closed. Any subset of $`D`$ may open. Queries $`Q`$ lie in $`P`$. A target must be open to count, and a zero-length path counts. One completion must explain all answers.

**Phase 3O to 4A.** Retained paths survive every completion. Opening all unknowns gives the upper bound, including paths that end at hidden targets. A negative query forbids its entire known-open component from reaching a target. If such a component already contains a target, the requirements fail immediately. Otherwise close the hidden neighbours of all those components and open every other unknown. A successful path in any admissible world could not use one of those neighbours, since a negative could follow it to the target. Every required success therefore survives in this construction if it was jointly possible. This gives the greatest yes set $`M(N)`$ avoiding the specified negatives $`N`$. It does not say all the closed neighbours must be closed in every feasible world.

**Theorem 1.** For two attainable answers, forbid everything outside their union. The greatest set just constructed contains both and cannot exceed that union. Thus unions are attainable. For a possible start $`s`$, intersect all attainable sets containing it to obtain $`I(s)`$. This passes every pair check. Positives coexist with everything open, negatives with everything hidden closed, and each omitted query can be absent in some world containing $`s`$ and hence all of $`I(s)`$. If local checks suffice, $`I(s)`$ must be attainable. Conversely every nonempty locally valid pattern is a union of these least sets if they are attainable. An empty pattern passes only when closing all hidden sites gives no successes. The same union formula applies to any nonempty intersection of attainable answers. In the reverse direction finite intersection closure gives $`I(s)`$ directly. Finally, forbidding the complement of $`I(s)`$ tests whether $`s`$ survives, which is exactly the path test. Forced positives are already in every $`I(s)`$. An impossible start has no such intersection to compute.

### A second route to the necessity in Theorem 2

The following argument starts from two actual completions instead of shrinking a list of negatives. It still uses Theorem 1 and the greatest-set lemma.

If pair checks fail, take attainable sets $`A,B`$ whose intersection is unattainable. Here $`B`$ denotes a second answer set. Write

```math
N=Q\setminus(A\cap B),\qquad
s\in(A\cap B)\setminus M(N).
```

Such a start exists because $`M(N)`$ avoids $`N`$ and cannot equal the unattainable intersection. Let $`K`$ be the component of $`s`$ after closing the hidden neighbours of the negative components and opening all other unknowns. It has no open target. No negative component meets $`K`$, since its queries would then be connected to $`s`$ through known-open sites and would succeed in both worlds.

Follow a successful path from $`s`$ in each original world. The first vertex outside $`K`$ must be one of the excluded hidden neighbours. Call these vertices $`x`$ and $`y`$. Each touches at least one known-open component meeting $`N`$. Every negative query in a component touched by $`x`$ succeeds in the first world and thus fails in the second. The reverse holds for $`y`$. Consequently the two sets of touched negative components are disjoint, and $`x\ne y`$.

Choose one adjacent retained vertex from each such side. These two vertices have no edge to each other, to $`K`$, or to the opposite gateway. Join $`x`$ and $`y`$ by a shortest path whose interior is nonempty and lies in $`K`$. A chord other than the endpoint edge would shorten that path while keeping an interior vertex.

- Without an endpoint edge, appending the two chosen vertices gives an induced path with at least five vertices.
- With that edge and one interior vertex, the result is a bull.
- With that edge and two interior vertices, the result is a four-cycle with leaves on adjacent corners.
- With that edge and three or more interior vertices, the first leaf, its gateway and the first three interior vertices give an induced five-vertex path.

For the converse, the original witnesses close all vertices outside each shape. This use of **induced** copies is essential. Adding a direct start-to-target edge to the six-site example removes its conflict.

## A sharp bound on the number of vertices

A partial pattern is **minimal** if it is impossible but dropping any one answer makes it possible. Consider a minimal conflict involving at least three queries. It has exactly one required success and $`r\ge2`$ required failures. Indeed, the failures alone are possible by minimality if there is a success. With no successes, closing all hidden vertices would settle the pattern unless a single failure was impossible. The greatest-set lemma now shows that some one required success is blocked by the failures alone. Any other required success would be redundant.

Let $`n`$ count all vertices. Then

```math
n\ge 2r+1.
```

There are $`r+1`$ distinct queries. Each time we drop one failure $`j`$, a successful path becomes possible. Its first step out of the previously reachable component must use a hidden vertex blocked by $`j`$ alone. Such a vertex cannot serve two different dropped failures. Thus there are at least $`r`$ further vertices. This is exactly the role of the first-restored-vertex argument in [the proof](THEORY.md#proof-of-necessity).

If all targets are known open, or if there is only one target, the sharper bound is

```math
n\ge 2r+2.
```

With known-open targets, at least one lies outside the queries. A queried target could never be required to fail, and its success would be redundant. It is distinct from the hidden gateways. With just one hidden target, every successful path must include it. It cannot be a private gateway for failure $`j`$, since then every success would force $`j`$ to succeed, contradicting feasibility of that pair. A sole closed target makes even a single success impossible.

**Both sizes are attained for every integer $`r\ge2`$.** Give $`s`$ one hidden gateway per negative leaf. Each gateway touches $`s`$ and its own leaf. Make the gateways themselves the targets for the smaller construction. For the larger one, give the gateways a common additional known-open target instead, as in [Phase 4A](../phase4a/MANUSCRIPT.md). Opening any gateway makes its own leaf succeed. Dropping a failure permits just that gateway to open. Dropping the success permits all gateways to close. No smaller subset of those answers can reveal the conflict.

The bound concerns vertices needed to realise one minimal conflict. It gives no estimate of how often a reconstruction algorithm produces that conflict.

## Reproducible checks

From the repository's Python directory run the following with assertions enabled.

~~~sh
python -m unittest phase4b.test_boundary phase4b.test_audit
python -m phase4b.audit
~~~

[Audit code](audit.py) · [Recorded output](audit.txt) · [Regression tests](test_audit.py)

The new search partitions labelled graphs into orbits using adjacent vertex swaps. These generate all permutations. For each representative it merges connected blocks along open edges for every open set, enumerates achievable answers and literally joins their singleton and pair projections. It compares the existence of extra answers with failure of intersection closure. Separately it checks the three exact edge templates, including all induced subgraphs by recursively deleting one vertex. The search imports neither the original graph catalogue nor the production classifier.

| Vertices | Graph classes | Some failure | One target | Only known-open targets | One known-open target |
|---|---:|---:|---:|---:|---:|
| 1–4 | 18 | 0 | 0 | 0 | 0 |
| 5 | 34 | 2 | 0 | 0 | 0 |
| 6 | 156 | 36 | 2 | 2 | 2 |
| 7 | 1,044 | 557 | 64 | 66 | 64 |

Each column counts graphs admitting at least one failure under that restriction. The columns overlap. The agreement between the two single-target columns also follows directly. If a sole hidden target is made known open, the only answer that can disappear is the empty set. Any missing intersection of two attainable answers before this change was nonempty, so both witnesses and their missing intersection persist.

**Coverage.** A fixed-closed vertex can be deleted. Conversely any smaller induced instance can be embedded by closing the rest. For one hidden site or fewer the answers form a chain. Fewer than three non-forced open components leave at most two independent coordinates. Duplicates in a component must agree, and projection to fewer queries preserves intersection closure. These reductions rely on the fixed-instance argument above. The search is exhaustive over graph classes through seven vertices with these reductions, not over every labelled input. The output's tested column counts retained partition and target choices after reductions, before deletion inheritance.

The separate five-vertex regression enumerates all 34 graph representatives, every open, hidden, closed and query assignment, all target subsets and every prediction on the queries. That gives 1,114,112 configurations and 3,400,000 predictions including forced-coordinate corrections. The classifier is checked against the independently constructed families, including its returned counterexample, ambiguity counts and classification after clipping. The sharp constructions are also tested for two through five failures.

These are finite tests and mathematical arguments. No geographic data were reanalysed. The audit does not establish a theorem for directed networks, dependent hidden states, uncertain edges or inaccurate retained labels.

