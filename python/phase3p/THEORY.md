# How much can a consistent map recover?

These are direct derivations for the [Phase 3O model](../phase3o/paper.pdf). No priority claim is made. A field has a known finite undirected graph, a fixed set of targets, observed open and closed vertices, and unrestricted binary hidden vertices. Each query starts at an observed open vertex. A yes means there is an open path to any open target. The same hidden assignment applies to all queries in the field. Distances count differing answers.

## 1. Exact minimum correction

Let $`\mathcal F`$ be all answer vectors attained as the hidden assignment varies. Closing all hidden vertices gives $`L`$ and opening all gives $`U`$. By monotonicity every feasible vector lies coordinatewise between them. Let $`A`$ be the coordinates where $`L`$ and $`U`$ differ, with size $`m`$. Let $`h`$ be a prediction and $`q`$ its coordinatewise clipping. In binary notation, $`q_i=\max(L_i,\min(h_i,U_i))`$. This changes a prediction only if both bounds agree against it.

For any feasible vector $`z`$,

```math
d(h,z)=d(h,q)+d(q,z).
```

Here $`d`$ is the number of different answers. Each change belongs to exactly one of the two steps, so the counts add.

The first term counts forced changes outside $`A`$. The second counts changes inside $`A`$. Thus the nearest feasible answers to $`h`$ and $`q`$ coincide, including every tie. There is no need to revisit the forced answers or to consult the reference.

A direct search flips subsets of $`A`$ in increasing order of size until one size yields feasible answers. The implementation accelerates this search. First check $`q`$ itself. On failure, group ambiguous starts connected by observed open paths. All starts within a group must agree in every completion. Branch on a single bit per group and add the number of changed answers in that group to the partial cost. If $`q`$ has $`k`$ ones on $`A`$, the two extreme completions give costs $`k`$ and $`m-k`$. Initialise the upper bound to $`\min(k,m-k)`$. Prune only when partial cost strictly exceeds the best bound so that ties survive. At each leaf test joint feasibility and retain all solutions at the smallest cost seen. Every optimal vector follows a unique unpruned branch. With $`c`$ groups there are at most $`2^c`$ leaves. Storage for all ties can also be exponential.

**Feasibility oracle.** Flood from proposed negative starts through retained open vertices only. Call this region $`R`$. Close hidden neighbours of $`R`$ and open all other hidden vertices. Test the requested answers. No successful path in a feasible world can touch $`R`$ or one of its hidden neighbours, since this would connect a negative start to a target. Consequently this assignment preserves every required success if a feasible world exists. $`R`$ cannot contain an open target in such a world. This also handles hidden targets. See [proof and antecedents](../phase3o/REVIEW.md) and [implementation](../phase3o/joint.py).

## 2. A sharp recovery limit

Fix the observations and the graph. With no distributional assumptions, exact recovery of the answer vector for every completion is possible if and only if $`m`$ is zero. This says nothing about uniqueness of hidden labels themselves.

**Deterministic bound.** Any prediction has errors against $`L`$ and $`U`$ summing to at least $`m`$. An adversary choosing a feasible completion can therefore force at least $`\lceil m/2\rceil`$ errors. If the output must be feasible and all $`m`$ starts depend on a single hidden switch, the only answers are all yes and all no. A deterministic feasible prediction then has worst-case loss $`m`$. The switch graph consists of $`m`$ open leaves, one open target leaf and one hidden centre.

**Randomised bound.** For any random prediction, the sum of expected losses against $`L`$ and $`U`$ is at least $`m`$. Against a completion fixed before the random draw, worst-case expected loss is at least $`m/2`$. Choose the entire vector $`L`$ or $`U`$ with equal probability. Every draw is jointly feasible and every feasible truth incurs exactly $`m/2`$ expected errors because each ambiguous coordinate disagrees with exactly one extreme. This proves equality, even with a coherence constraint. It is a theoretical benchmark. It says nothing about typical errors or the actual probability of either extreme.

**No guarantee of improvement from coherence alone.** For any differing pair of clipped and repaired answers $`q`$ and $`z`$, the change in loss from $`q`$ to $`z`$ against $`L`$ is the opposite of that against $`U`$. Strict improvement in every world is impossible. If the number of yes answers changes, at least one of these two worlds is strictly worse. In the two-start switch example $`q=(1,0)`$ always has one error. Repairing to $`(0,0)`$ gives zero or two depending on the hidden state.

## 3. Why exact general correction can be expensive

A direct reduction from minimum set cover explains the difficulty. Take $`r`$ sets covering a finite nonempty universe. Make one open target linked to $`r`$ hidden vertices, one per set. Give each hidden vertex a private open leaf predicted no. For each element add $`r+1`$ open copies predicted yes, each adjacent precisely to the hidden vertices whose sets contain that element. Use no other edges. Query all copies and private leaves.

Every open hidden vertex reaches the target directly. Its private leaf succeeds exactly when it opens. An element copy succeeds exactly when some selected set covers its element. The loss is therefore

```math
\operatorname{loss}=k+(r+1)u.
```

Here $`k`$ counts selected sets, $`r`$ counts available sets and $`u`$ counts uncovered elements. Even one uncovered element costs more than selecting every available set.

Opening every hidden vertex costs $`r`$. Any optimum covers every element and hence gives a minimum set cover. All queried bits are ambiguous, so coordinate clipping changes nothing. This is a polynomial reduction for general undirected graphs. A proposed assignment is checkable by one reachability search. The decision version is consequently NP-complete by the standard set cover result. The reduction does not establish hardness on the specific geographical graph family used in the replay.

## 4. Scope

The unit is a single field. Different masks of the same county reuse observations. Their hypothetical completions cannot be assumed independently selectable for a single historical reality. Summing fieldwise uncertainty counts describes exposure to ambiguity. It does not imply a simultaneous adversarial lower bound across the entire replay. Directed edges, costs, constraints across schedules or unknown graph structure require new analysis.
