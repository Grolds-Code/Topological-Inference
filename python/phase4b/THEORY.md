# When do pairwise reachability checks suffice?

Working proof for independent mathematical review, 27 December 2026. The fixed-instance test follows the [locked design](PROTOCOL.md). The graph-only result in Theorem 2 emerged after the geographic replay and is exploratory. Neither result carries a priority claim.

## Start with a five-site example

Imagine a path with a start in the middle, one hidden target on each side, and an open leaf beyond each target. A proposed map says the middle reaches a target but neither leaf does. Opening the left target makes the left leaf succeed. Opening the right one makes the right leaf succeed. Closing both defeats the middle. Each pair of answers can hold separately, but the three answers cannot hold together.

### Reading the notation

- A **yes** means a start can reach at least one open target along an open path. It does not mean the start itself is a target.
- $`j`$ is one vertex. $`\lbrace j\rbrace`$ is the set containing just that vertex. If $`J=\lbrace 2,5,7\rbrace`$, then $`J\setminus\lbrace 5\rbrace=\lbrace 2,7\rbrace`$. Read $`\setminus`$ as “remove these members”.
- $`A\subseteq B`$ means every member of $`A`$ is in $`B`$. The union $`A\cup B`$ includes members in either set. The intersection $`A\cap B`$ keeps only those in both.
- $`G[S]`$ keeps the vertices in $`S`$ and all original edges between them. A **component** is a group of vertices connected to each other, with no route to any other vertex in that graph.

## Model

Let $`G=(V,E)`$ be a finite simple undirected graph. Write $`P`$ for the known open vertices and $`D`$ for the unknown vertices. These sets are disjoint. The remaining vertices are known closed. The target set $`B \subseteq V`$ may include unknowns. The set of queried starts is $`Q \subseteq P`$.

A completion opens exactly the vertices in $`P \cup X`$, where $`X \subseteq D`$. Let $`R(X)`$ be the set of starts in $`Q`$ that reach an open target in the induced graph $`G[P \cup X]`$. Paths of length zero count. The family of attainable yes sets and its two extremes are

```math
\mathcal{F} = \lbrace R(X) \mid X \subseteq D\rbrace,
\qquad L = R(\varnothing),
\qquad U = R(D).
```

Here $`L`$ contains the starts that succeed even if every unknown is closed. The larger set $`U`$ includes every start that could succeed if all unknowns opened. The gap $`U\setminus L`$ contains exactly the questions the observed labels cannot settle.

A proposed yes set $`A \subseteq Q`$ passes the local checks if each singleton and each pair agrees with some attainable answer, possibly a different one each time. Equivalently,

```math
\forall S \subseteq Q,\quad
1 \leq |S| \leq 2
\implies
\exists F \in \mathcal{F} \text{ such that } F \cap S = A \cap S.
```

In plain language, pick one or two starts. Can you assign the unknown states so that the answers agree with the proposed map at those starts? The assignment may change when you pick a different pair.

**Pairwise sufficiency** means that every such $`A`$ belongs to $`\mathcal{F}`$. This property is also called 2-decomposability, with unary checks included for small domains.

## Theorem 1. A test for a fixed instance

For each $`s \in U`$, define the set of queries forced to succeed whenever $`s`$ succeeds by

```math
I(s) = \bigcap_{\substack{F \in \mathcal{F} \\ s \in F}} F.
```

For example, if the only attainable sets containing $`s`$ are $`\lbrace s,a\rbrace`$ and $`\lbrace s,a,b\rbrace`$, then $`I(s)=\lbrace s,a\rbrace`$. Success at $`s`$ guarantees success at $`a`$, while $`b`$ can go either way.

The following statements are equivalent.

1. Pairwise checks suffice.
2. For every $`s \in U`$, the set $`I(s)`$ is attainable.
3. The family $`\mathcal{F}`$ is closed under binary intersection.
4. For every $`s \in U`$, a path from $`s`$ to a target exists in $`G[P \cup D]`$ after deleting every hidden neighbour of every retained open component meeting $`Q \setminus I(s)`$.

### Proof

**The greatest attainable set avoiding specified negatives.** Let $`N \subseteq Q`$ be a set of required negatives with $`N \cap L = \varnothing`$. Let $`C(N)`$ be the union of the connected components of $`G[P]`$ meeting $`N`$. Denote their hidden neighbours by

```math
H(N) = \lbrace d \in D \mid \exists v \in C(N),\ \lbrace d,v\rbrace \in E\rbrace.
```

Think of $`H(N)`$ as the hidden sites just outside the open regions containing the required negatives. To keep those regions disconnected from targets, the construction closes these neighbouring sites.

Opening exactly $`D \setminus H(N)`$ among the hidden vertices isolates $`C(N)`$ from all open targets. Any successful path consistent with the negatives in $`N`$ must avoid $`C(N)`$ and its open neighbours. Otherwise, a required negative could follow an undirected connection to that path and reach a target. Consequently,

```math
M(N) = R\bigl(D \setminus H(N)\bigr)
```

is the greatest attainable yes set avoiding $`N`$. It includes every start that can succeed while all starts in $`N`$ fail, and all those successes can occur together. This is the [Phase 4A criterion](../phase4a/MANUSCRIPT.md).

In particular, $`\mathcal{F}`$ is closed under unions. For $`A,A' \in \mathcal{F}`$, set $`N = Q \setminus (A \cup A')`$. Then $`M(N)`$ contains both sets and excludes everything outside their union. Hence $`M(N) = A \cup A'`$.

**$`(1) \Rightarrow (2)`$.** The set $`I(s)`$ passes all local checks. Two positives coexist in $`U`$ and two negatives in $`L`$. For $`i \in I(s)`$ and $`j \in Q \setminus I(s)`$, some attainable set containing $`s`$ omits $`j`$, and that set includes $`i`$. Pairwise sufficiency therefore gives $`I(s) \in \mathcal{F}`$.

**$`(2) \Rightarrow (1)`$.** For any locally consistent answer $`A`$, each $`s \in A`$ forces $`I(s) \subseteq A`$. Since $`s \in I(s)`$, a nonempty $`A`$ satisfies

```math
A = \bigcup_{s \in A} I(s) \in \mathcal{F}.
```

If $`A = \varnothing`$, the singleton checks imply $`L = \varnothing`$, so $`A`$ is attainable as well.

**$`(3) \Rightarrow (2)`$.** The intersection defining $`I(s)`$ is finite and nonempty as a family of sets because $`s \in U`$. Binary intersection closure therefore gives $`I(s) \in \mathcal{F}`$.

**$`(2) \Rightarrow (3)`$.** For $`A,A' \in \mathcal{F}`$ with nonempty intersection,

```math
A \cap A' = \bigcup_{s \in A \cap A'} I(s) \in \mathcal{F}.
```

If the intersection is empty, then $`L = \varnothing`$ and the empty set is attainable.

**$`(2) \Leftrightarrow (4)`$.** For $`N = Q \setminus I(s)`$, we have $`M(N) \subseteq I(s)`$. If $`s \in M(N)`$, then $`I(s) \subseteq M(N)`$ by definition. Conversely, if $`I(s)`$ is attainable, then $`M(N)`$ contains it by maximality. Thus

```math
I(s) \in \mathcal{F}
\iff s \in M\bigl(Q \setminus I(s)\bigr),
```

which is exactly the path condition in statement 4. $`\square`$

### Algorithm

Discard impossible starts and separate forced positives. For each component of $`G[P]`$ containing an ambiguous query $`t \in U \setminus L`$, compute $`M(\lbrace t\rbrace)`$. For $`s \in U`$, the implication test is

```math
t \in I(s) \iff s \notin M(\lbrace t\rbrace).
```

Queries in one component share their answer. Test the path condition once per component representative. If $`I(s) \notin \mathcal{F}`$, then $`I(s)`$ itself is a full locally consistent counterexample.

With $`c`$ ambiguous query components, a list-based implementation needs two extreme floods, at most $`2c`$ additional floods and $`O(c^2)`$ bookkeeping. The total running time is

```math
O\bigl((c+1)(|V|+|E|)\bigr).
```

The supplied Python implementation uses packed integer masks, whose costs depend on bit length. This recognises the property without enumerating all hidden assignments. It does not solve the nearest feasible answer problem on arbitrary instances.

The abstract set-family equivalence is classical after removing fixed coordinates. The graph-specific part is how to obtain and test the implication neighbourhoods from the original graph. See [related work](PRIOR_ART.md).

## Theorem 2. A characterisation independent of the labels

Call a graph universally pairwise sufficient when the property holds for **every** partition into known open, known closed and hidden vertices, every choice of targets including hidden ones, and every subset of known open vertices as queries.

**Claim.** This universal property holds exactly when the graph contains none of the following as an **induced** subgraph.

- A five-vertex path $`P_5`$.
- A bull, consisting of a triangle with one leaf attached to each of two different vertices.
- A chordless four-cycle $`C_4`$ with one leaf attached to each of two adjacent corners.

![Three forbidden configurations and their labels](obstructions.svg)

### Proof that each shape permits a failure

Close every vertex outside the induced copy. Hide the two neighbours of the leaves and make exactly those hidden vertices targets. Open the remaining vertices of the copy. Query both leaves and one internal open vertex between the targets. Require the internal vertex to succeed and both leaves to fail. Both negative answers coexist if neither target opens. The positive answer can coexist with either negative by opening only the other target. But any successful path opens at least one target, connecting its leaf. For the square, the other internal vertex is open and unqueried.

### Proof of necessity

Suppose a locally admissible yes set $`A \subseteq Q`$ is impossible. Put $`N = Q \setminus A`$. Since $`N \cap L = \varnothing`$, the set $`M(N)`$ exists. Choose $`s \in A \setminus M(N)`$. Shrink $`N`$ to an inclusion-minimal subset $`J`$ that still prevents $`s`$ from reaching a target. In symbols,

```math
s \notin M(J)
\quad\text{and}\quad
s \in M\bigl(J \setminus \lbrace j\rbrace\bigr)
\quad\text{for every } j \in J.
```

In words, all the required failures in $`J`$ together prevent $`s`$ from succeeding. Remove any one of them and a route becomes possible. Minimality here means that every member matters. Another conflicting set could be smaller.

We have $`|J| \geq 2`$ because $`s`$ is individually possible and every pair passes. No two members of $`J`$ lie in the same component of $`G[P]`$, since their excluded hidden neighbourhoods would coincide.

**The component containing the start.** Let $`K`$ be the vertex set of the component containing $`s`$ in the induced graph

```math
G\bigl[P \cup \bigl(D \setminus H(J)\bigr)\bigr].
```

First remove the blocked hidden sites $`H(J)`$ from $`D`$, then add back all the known open sites $`P`$. The region reachable from $`s`$ in this graph is $`K`$. It contains no target. Each negative component $`C(\lbrace j\rbrace)`$ is isolated in this graph and disjoint from $`K`$, since otherwise $`s`$ would force $`j`$. No vertex of $`K`$ is adjacent to any vertex of $`C(\lbrace j\rbrace)`$.

**The first restored vertex.** For each $`j \in J`$, dropping $`j`$ from the required negatives restores a successful path from $`s`$ by minimality. Let $`d_j`$ be the first vertex of that path outside $`K`$. Every previously allowed neighbour of $`K`$ already belongs to $`K`$. The vertex $`d_j`$ must therefore be one of the hidden vertices restored by dropping $`j`$ alone. Equivalently,

```math
d_j \in H(J) \setminus H\bigl(J \setminus \lbrace j\rbrace\bigr).
```

Read the inner difference first. Write $`J_{-j}=J\setminus\lbrace j\rbrace`$. This drops the requirement that $`j`$ must fail. It does **not** delete vertex $`j`$ from the graph. The outer difference keeps the hidden sites that were blocked before and become available now.

For example, suppose $`J=\lbrace i,j\rbrace`$, $`H(J)=\lbrace x,y,z\rbrace`$ and $`H(\lbrace i\rbrace)=\lbrace x,y\rbrace`$. Then only $`z`$ is restored, so the first step out of $`K`$ must be $`d_j=z`$.

Thus $`d_j`$ touches $`K`$ and some retained vertex $`a_j \in C(\lbrace j\rbrace)`$, but touches none of the other negative components.

**Extracting an induced subgraph.** Pick distinct $`i,j \in J`$. The vertices $`d_i`$ and $`d_j`$ are distinct. The vertices $`a_i`$ and $`a_j`$ are nonadjacent, and neither touches $`K`$. There are no cross edges between $`a_i`$ and $`d_j`$ or between $`a_j`$ and $`d_i`$.

Choose a shortest path from $`d_i`$ to $`d_j`$ with at least one internal vertex and all internal vertices in $`K`$. Write it as

```math
(d_i,v_1,\ldots,v_k,d_j),
\qquad k \geq 1,\quad v_1,\ldots,v_k \in K.
```

Here $`k`$ counts the vertices strictly between the two endpoints. The four cases below depend on that count and whether the endpoints have an edge between them.

Such a path exists because $`K`$ is connected. It has no chord except possibly the edge joining its endpoints.

- **Nonadjacent endpoints.** Appending $`a_i`$ and $`a_j`$ makes an induced path of at least five vertices. Take any five consecutive vertices.
- **Adjacent endpoints with $`k=1`$.** Adding both leaves gives the bull.
- **Adjacent endpoints with $`k=2`$.** Adding both leaves gives the four-cycle configuration.
- **Adjacent endpoints with $`k \geq 3`$.** The vertices $`a_i,d_i,v_1,v_2,v_3`$ induce a five-vertex path.

This proves necessity and completes the argument. $`\square`$

### What this result allows us to conclude

 The universal statement allows other vertices to be closed and hidden vertices to be targets. A graph containing a forbidden shape may be perfectly safe under the actual labels. A tree with a single fixed target, for instance, has unique paths to that target. For any individually possible start, opening only the hidden vertices on its unique path yields its least attainable yes set by monotonicity. Pair checks then suffice by Theorem 1. This single-target example does not apply to the two-target path in the figure.

## Follow-up proof audit

The [audit](AUDIT.md) gives a second necessity argument, derives sharp vertex counts for minimal conflicts, and shows why one known target can still permit a failure on a graph with a cycle. A separate enumeration extends the check through seven vertices. These are exploratory additions after the original protocol.

## Falsification checks

[universal.py](universal.py) enumerates one representative per isomorphism class through six vertices, generating relabelling orbits and checking coverage of all labelled graphs. It compares induced-shape detection with existence of a failure of intersection closure found by direct transitive closure over hidden worlds. It tests $`Q = P`$, which suffices because projection preserves intersection closure. Closed targets can be ignored. Fewer than two hidden vertices give a chain, and fewer than three open components leave at most two independent answer coordinates. These cases cannot fail. The search stops at the first counterexample per graph. All 208 classes agreed, including the six-vertex square configuration missed by a path-and-bull-only rule. These are graph classes, unrelated to the coincidental count of 208 Kenya conflicts.

[Tests](test_boundary.py) additionally compare the fixed-instance classifier with explicit pair projections and full worlds for every simple four-vertex graph, every four-state vertex assignment and all target subsets (262,144 configurations), 750 seeded larger examples and a five-vertex tree with varying targets and queries. Computational checks cannot substitute for an independent proof review.
