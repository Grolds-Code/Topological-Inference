# How many answers must be checked together?

Working arguments, 29 December 2026. Internal review only. [Test plan](PROTOCOL.md) · [Results and limitations](README.md) · [Python implementation](hierarchy.py)

## 1. What a check means

Use the [Phase 4B model](../phase4b/THEORY.md). A finite simple undirected graph has known-open sites $`P`$, hidden sites $`D`$ and known-closed sites elsewhere. Every subset $`X\subseteq D`$ may open. A query at a known-open site succeeds if it can reach any open target in $`G[P\cup X]`$, including itself. The target set is fixed within the instance and may include hidden sites. Let $`Q\subseteq P`$ be the queries and $`R(X)`$ the successful queries.

A check of order $`k`$ examines every subset of **at most** $`k`$ specified answers. Each subset needs some consistent completion. A global explanation needs one completion for all specified answers. We count orders starting at one even when every pattern is possible.

- **Full order** is the smallest sufficient order when every query has a proposed answer.
- **Partial order** must also work when some proposed answers are omitted. Omitted queries remain in the network.

A single global feasibility check is already cheap. The question is whether inspecting only small groups can ever miss a contradiction.

## 2. Exact orders on a fixed instance

Let $`L=R(\varnothing)`$ be the certain successes. For proposed negatives $`N\subseteq Q\setminus L`$, let $`C(N)`$ be their combined known-open components. Close every hidden neighbour of $`C(N)`$ and open every other hidden vertex. Write $`M(N)`$ for the resulting successful queries.

This is the greatest attainable set avoiding $`N`$. Indeed, no successful path in a feasible completion could use a neighbour we closed, because then a negative could reach its target along that path. All feasible successes therefore survive. Conversely the construction isolates the negatives from all targets. This is the [common-completion lemma](../phase4a/MANUSCRIPT.md).

Write $`B_N=Q\setminus(N\cup M(N))`$ for the other queries blocked by the negatives. For each $`s\in B_N`$ define

```math
b(s,N)=\min\lbrace |J|:J\subseteq N,\ s\notin M(J)\rbrace.
```

This counts the fewest negative answers that contradict a yes at $`s`$. It can be zero when $`s`$ is impossible even without negatives. Let $`\mathcal N`$ contain the negative sets above with $`B_N\ne\varnothing`$. Use zero for an empty outer maximum. Then

```math
k_{\mathrm{full}}=1+\max_{N\in\mathcal N}\min_{s\in B_N} b(s,N),
```

```math
k_{\mathrm{partial}}=1+\max_{N\in\mathcal N}\max_{s\in B_N} b(s,N).
```

**Proof.** A negative in $`L`$ gives a one-answer contradiction. Otherwise, for positives $`Y`$ disjoint from $`N`$, infeasibility means some $`s\in Y`$ lies in $`B_N`$. Every infeasible restriction also has such a single blocked positive by the same lemma. So the shortest contradiction uses one positive and its cheapest blocking subset. On a full map all of $`B_N`$ are proposed positive. Use the cheapest contradiction among them. For a partial pattern one may specify only the hardest blocked positive and the negatives. Maximising gives the formulas, including the convention when no contradictions exist.

**Computation.** Process negative sets by increasing size. For each blocked start, compare the size of the whole set with its recorded costs after each one-element deletion, ignoring missing costs. Every proper subset lies inside one such deletion. This avoids enumerating hidden worlds but may still use exponentially many query subsets. Use the faster [Phase 4B classifier](../phase4b/boundary.py) when only the pair question matters.

### Why the two orders can be arbitrarily far apart

Let $`r\ge2`$ hidden targets have independent binary choices, meaning all assignments are allowed. Each known-open query $`x_i`$ touches just target $`i`$. Add known-open queries $`z_j`$ touching the first $`j`$ targets for $`2\le j\le r`$. There are no other edges. A query succeeds precisely when a neighbouring target opens. Write $`z_1=x_1`$. Then

```math
z_j=z_{j-1}\lor x_j,\qquad 2\le j\le r.
```

In words, each new answer says whether any earlier target or the new one is open. On a full map, each equation involves at most three answers. Satisfying them all gives a completion by setting target $`i`$ to $`x_i`$. Pairs do not suffice. Set $`x_1=x_2=0`$, $`z_2=1`$, all later copies to zero and all later prefixes to one. Any two zeroes coexist with everything closed. Any two ones coexist with everything open. For a mixed pair open one of the first two targets avoiding the requested zero. Thus the full order is three.

Now keep only a yes at $`z_r`$ and no at every $`x_i`$. Together they are impossible. Drop any no and its target can open. Drop the yes and all targets can close. This forces partial order at least $`r+1`$. For the reverse bound, a blocked positive has all its neighbouring targets covered by the negative queries' neighbourhoods. Pick one negative per neighbouring target. At most $`r`$ suffice. Thus

```math
k_{\mathrm{full}}=3,\qquad k_{\mathrm{partial}}=r+1.
```

For four targets this means three checks at a time suffice on the full map, but a contradiction can require five answers after the intermediate answers are omitted.

## 3. An exact graph criterion for every order

Now vary all labels, targets and query choices on a fixed graph. Full and partial universal guarantees coincide because any specified subset can itself be chosen as the query set. For $`k=1`$, singleton checks always suffice exactly when each connected component has at most two vertices. In such a component two queries leave no hidden choice, and distinct components combine independently. In any larger component take a three-vertex path, make one endpoint a hidden target and the other two vertices open queries. Close everything else. Both queries agree but either value is possible, so opposite answers defeat singletons.

**Theorem.** For $`k\ge2`$, some instance defeats order $`k`$ exactly when the graph has all of the following disjoint parts.

1. A nonempty connected vertex set $`K`$.
2. An independent set $`A=\lbrace a_1,\ldots,a_k\rbrace`$ with no edges to $`K`$.
3. Distinct gateways $`d_1,\ldots,d_k`$ each adjacent to $`K`$ and satisfying

```math
N_G(d_i)\cap A=\lbrace a_i\rbrace.
```

Here $`N_G`$ means open neighbourhood. Each gateway touches its own leaf and no other selected leaf. Edges between gateways are allowed. Each leaf is a leaf in the selected subgraph, regardless of neighbours outside it.

**Construction.** Close all other vertices. Open the core and leaves. Hide the gateways and make them exactly the targets. Require one core query to succeed and all leaves to fail. To omit a leaf requirement, open just its gateway. To omit the positive, close all gateways. Thus every proper restriction is possible but the full set of $`k+1`$ answers is impossible.

**Necessity.** Choose an inclusion-minimal infeasible restriction of a proposal passing order $`k`$. By Section 2 it has one positive $`s`$ and a set $`J`$ of at least $`k`$ negatives. In the construction of $`M(J)`$ let $`K`$ be the component containing $`s`$. It contains no target. No negative component meets $`K`$, since the construction isolates those components and a known-open connection to $`s`$ would already violate a pair. Distinct negatives occupy distinct known-open components, as otherwise one could be dropped.

For each $`j\in J`$ drop its negative requirement. By minimality the greatest-set construction now permits a successful path from $`s`$. The first step out of $`K`$ must use a newly available hidden site. In the notation of [Phase 4B](../phase4b/THEORY.md#proof-of-necessity), this is

```math
d_j\in H(J)\setminus H\bigl(J\setminus\lbrace j\rbrace\bigr).
```

It touches the known-open component of $`j`$ and no other negative component. Choose such a neighbour $`a_j`$. Different negative components are nonadjacent, and none touches $`K`$ in the constructed graph. The gateways are distinct because each is private to one component. Choose any $`k`$ of these pairs. This proves necessity.

**Recognition.** Try each independent set $`A`$ of size $`k`$. Delete $`A`$ and all its neighbours. For each remaining connected component, inspect its boundary for private gateways covering every selected leaf. Any qualifying core survives inside one such component. Enlarging the core to that component preserves all its gateways and cannot introduce a leaf edge. Thus the search is exact. With adjacency lists and constant-time membership marks the time bound for $`n`$ vertices and $`m`$ edges is

```math
O\!\left(\binom nk(n+m)\right),\qquad 2k+1\le n.
```

Smaller graphs cannot contain the required parts. This is polynomial for fixed $`k`$ and can be expensive as $`k`$ grows. With exactly $`2k+1`$ vertices the core must be a singleton. Only edges among the $`k`$ gateways remain free. At $`k=3`$ there are four choices up to relabelling, with zero, one, two or three gateway edges. Different edge counts distinguish them. This explains the four seven-vertex classes.

## 4. Trees and the limits of a forbidden list

Exploratory addendum derived after the primary search. Targets here may vary freely. With a single fixed target, the unique-path argument in [Phase 4B](../phase4b/AUDIT.md) still applies.

**Tree rule.** Delete all original leaves of a tree once, simultaneously, leaving $`T'`$. If fewer than three vertices remain, pair checks always suffice. Otherwise let $`b`$ be the number of leaves of $`T'`$. The least universally sufficient order among orders at least two is $`b+1`$.

**Proof.** In a witness with at least two gateways, every gateway survives the pruning. For the core, a singleton has at least two gateways. A larger core might have dangling ends, so first shrink it to the minimal subtree connecting the gateway attachment vertices. Each end then has a gateway neighbour. The gateways lie in distinct branches outside this smaller core because a tree has no cycle. Each branch in $`T'`$ contains a distinct leaf. Thus there are at most $`b`$ gateways and at least three surviving vertices are necessary. Conversely the non-leaves of $`T'`$ form a connected nonempty core. Take all leaves of the pruned tree as gateways and choose one original leaf adjacent to each. These satisfy Section 3.

**Consequence.** For each fixed $`k\ge4`$ there is no finite forbidden induced-subgraph list for universal order $`k`$, even on trees. Join two hubs by a path of arbitrary positive length. Give one hub two pendant paths of length two and the other hub $`k-2`$ such paths. Pruning once leaves exactly $`k`$ leaves. Deleting any vertex of the joining path separates the hubs, leaving at most one hub per component. In a component retaining a hub with $`a`$ arms, pruning gives at most $`a+1\le k-1`$ leaves if at least three vertices survive. Deleting a vertex on an arm instead removes that arm from the pruned tree, leaving at most $`k-1`$ leaves since both hubs still have at least one arm. Isolated sites cannot help. Every single deletion therefore restores the guarantee. It persists under further deletions because outside vertices can be closed. These are arbitrarily large minimal induced obstructions.

The result rules out a finite list of fixed shapes at these orders. It leaves the connected-region test intact. We make no finite-list claim here for general graphs at order three.

