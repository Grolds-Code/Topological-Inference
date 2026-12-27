# When do pairwise reachability checks suffice?

Working proof for independent mathematical review, 27 December 2026. The fixed-instance test follows the [locked design](PROTOCOL.md). The graph-only result in Theorem 2 emerged after the geographic replay and is exploratory. Neither result carries a priority claim.

## Model

Take a finite simple undirected graph G. Vertices are partitioned into known open P, known closed and unknown D. Every subset X of D may be opened. A fixed target set B may include unknowns. For queries Q contained in P, let R(X) be the starts in Q that reach an open target using only P ∪ X. Zero-length paths count. Write F for the family of these yes sets, L = R(∅), U = R(D). An answer passes local checks if each singleton and each pair agrees with some member of F, possibly a different member each time. Pairwise sufficiency means every answer passing these checks belongs to F. This property is also called 2-decomposability, with unary checks included for small domains.

## Theorem 1. A test for a fixed instance

For every s in U let I(s) be the intersection of all members of F containing s. It consists of exactly the queries forced to succeed whenever s succeeds. The following are equivalent.

1. Pairwise checks suffice.
2. Every I(s) is attainable.
3. F is closed under binary intersection.
4. For each s in U, a path from s to a target exists in P ∪ D after deleting every hidden neighbour of every retained open component meeting Q ∖ I(s).

**Proof.** First, if N is a set of required negatives disjoint from L, let C(N) be the union of their components in G[P]. Write H(N) for all hidden neighbours of C(N). Opening D ∖ H(N) isolates C(N) from all targets. Any successful path consistent with N must avoid C(N) and its open neighbours, otherwise an undirected connection allows a required negative to follow the path to a target. Consequently

    M(N) = R(D ∖ H(N))

is the greatest attainable yes set avoiding N. This is the [Phase 4A criterion](../phase4a/MANUSCRIPT.md). In particular F is union closed. For A and A' in F take N = Q ∖ (A ∪ A'). M(N) contains both sets and excludes everything outside their union, hence equals their union.

I(s) passes all pair checks. Two positives coexist in U and two negatives in L. For i in I(s) and j outside I(s), some state containing s omits j, and that state includes i. This proves 1 implies 2. Conversely, for any locally consistent answer A each s in A forces I(s) contained in A. If A is nonempty it equals the union of these sets. If empty, L is empty. Thus 2 implies 1. Finite intersection closure implies 2. Conversely, for two members of F, their intersection is the union of I(s) over their common elements, or is empty with L empty. This proves 2 implies 3. Finally M(Q ∖ I(s)) is contained in I(s), and if it includes s it contains I(s) by definition. This proves 2 equivalent to 4.

**Algorithm.** Discard impossible starts and separate forced positives. For each component of G[P] containing an ambiguous query t, compute M({t}). Then s forces t precisely when s is absent from this result. Queries in one component share their answer. Test the path condition once for each resulting component representative. A failed I(s) is itself a full locally consistent counterexample. With c ambiguous query components, a list-based implementation needs two extreme floods, at most 2c additional floods and O(c²) bookkeeping, or O((c+1)(|V|+|E|)) time. The supplied Python implementation uses packed integer masks, whose costs depend on bit length. This recognises the property without enumerating all hidden assignments. It does not solve the nearest feasible answer problem on arbitrary instances.

The abstract set-family equivalence is classical after removing fixed coordinates. The graph-specific part is how to obtain and test the implication neighbourhoods from the original graph. See [related work](PRIOR_ART.md).

## Theorem 2. A characterisation independent of the labels

Call a graph universally pairwise sufficient when the property holds for **every** partition into known open, known closed and hidden vertices, every choice of targets including hidden ones, and every subset of known open vertices as queries.

**Claim.** This universal property holds exactly when the graph contains none of the following as an **induced** subgraph.

- A five-vertex path.
- A bull, consisting of a triangle with one leaf attached to each of two different vertices.
- A chordless four-cycle with one leaf attached to each of two adjacent corners.

![Three forbidden configurations and their labels](obstructions.svg)

**Each shape permits a failure.** Close every vertex outside the induced copy. Hide the two neighbours of the leaves and make exactly those hidden vertices targets. Open the remaining vertices of the copy. Query both leaves and one internal open vertex between the targets. Require the internal vertex to succeed and both leaves to fail. Both negative answers coexist if neither target opens. The positive answer can coexist with either negative by opening only the other target. But any successful path opens at least one target, connecting its leaf. For the square, the other internal vertex is open and unqueried.

**Every failure yields one of these shapes.** Suppose a locally admissible yes set A is impossible. Put N = Q ∖ A. Since N misses L, M(N) exists. Choose s in A absent from M(N). Shrink N to an inclusion-minimal subset J that still prevents s from reaching a target. At least two negatives are needed, since s is individually possible and each pair passes. No two members of J lie in the same component of G[P], since their excluded hidden neighbourhoods would coincide.

Let K be the component of s in G[P ∪ (D ∖ H(J))]. It has no target. Each negative component C({j}) is isolated in this graph and disjoint from K, since otherwise s would force j. No vertex of K is adjacent to any vertex of C({j}).

For each j in J, restoring the hidden vertices allowed when j is dropped from J gives a successful path from s, by minimality. Its first vertex outside K, called dⱼ, belongs to H(J) ∖ H(J ∖ {j}). Indeed every previously allowed neighbour of K already belongs to K. Therefore dⱼ touches K and some retained vertex aⱼ in C({j}), but touches none of the other negative components.

Pick two distinct indices i,j. The vertices dᵢ and dⱼ are distinct, the vertices aᵢ and aⱼ are nonadjacent, and there are no cross edges aᵢ–dⱼ or aⱼ–dᵢ. Neither leaf touches K. Choose a shortest dᵢ-to-dⱼ path whose internal vertices lie in K, requiring at least one internal vertex. It exists by connectivity of K. It has no chord except possibly the edge joining its endpoints.

- If the endpoints are nonadjacent, appending aᵢ and aⱼ makes an induced path of at least five vertices. Take any five consecutive vertices.
- If the endpoints are adjacent and the path has one internal vertex, adding both leaves gives the bull.
- If the endpoints are adjacent and it has two internal vertices, adding both leaves gives the four-cycle configuration.
- If the endpoints are adjacent and it has at least three internal vertices, take aᵢ, dᵢ and the first three internal vertices. They induce a five-vertex path.

This proves necessity and completes the argument.

**Limits.** The universal statement allows other vertices to be closed and hidden vertices to be targets. A graph containing a forbidden shape may be perfectly safe under the actual labels. A tree with a single fixed target, for instance, has unique paths to that target. For any individually possible start, opening only the hidden vertices on its unique path yields its least attainable yes set by monotonicity. Pair checks then suffice by Theorem 1. This single-target example does not apply to the two-target path in the figure.

## Falsification checks

[universal.py](universal.py) enumerates one representative per isomorphism class through six vertices, generating relabelling orbits and checking coverage of all labelled graphs. It compares induced-shape detection with existence of a failure of intersection closure found by direct transitive closure over hidden worlds. It tests Q = P, which suffices because projection preserves intersection closure. Closed targets can be ignored. Fewer than two hidden vertices give a chain, and fewer than three open components leave at most two independent answer coordinates. These cases cannot fail. The search stops at the first counterexample per graph. All 208 classes agreed, including the six-vertex square configuration missed by a path-and-bull-only rule. These are graph classes, unrelated to the coincidental count of 208 Kenya conflicts.

[Tests](test_boundary.py) additionally compare the fixed-instance classifier with explicit pair projections and full worlds for every simple four-vertex graph, every four-state vertex assignment and all target subsets (262,144 configurations), 750 seeded larger examples and a five-vertex tree with varying targets and queries. Computational checks cannot substitute for an independent proof review.
