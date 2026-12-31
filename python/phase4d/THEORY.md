# How much information makes local checks sufficient?

Working derivations, 31 December 2026. [Internal plan](PROTOCOL.md) · [Results](README.md) · [Solver](design.py)

## 1. What buying an observation means

Use the [Phase 4C model](../phase4c/THEORY.md). A finite simple undirected graph has known-open vertices $`P`$, hidden vertices $`D`$, known-closed vertices elsewhere, targets $`T`$ and fixed queries $`Q\subseteq P`$. Every hidden assignment is allowed. A yes means an open path to an open target, including a path of length zero. One inspection reveals the correct binary status of one hidden vertex for unit cost. It does not change that status. All budgets below are worst-case counts, with no distribution on worlds.

At state $`(X,U)`$ the hidden sites already found open are $`X`$, the uninspected sites are $`U`$, and all other initially hidden sites are closed. The possible answer vectors are

```math
\mathcal F(X,U)=\lbrace R(X\cup Z): Z\subseteq U\rbrace.
```

Here $`R`$ returns the set of successful queries after adding the indicated sites to $`P`$. Use one of three stopping rules.

1. **Current sufficiency.** Every partial answer pattern consistent on every group of at most $`k`$ specified queries is jointly attainable in this family. Use the partial order of Phase 4C.
2. **Durable sufficiency.** Current sufficiency holds now and after every possible sequence of additional revelations, with the graph and queries fixed.
3. **Identification.** The family contains just one vector. Equivalently, all remaining sites closed and all remaining sites open give the same answers by monotonicity.

The third implies the second, which implies the first. The first two concern consistency only. Even a globally attainable prediction can be false. For checking just one proposed map, [Phase 4A](../phase4a/MANUSCRIPT.md) already decides feasibility without any visits.

## 2. Minimum budgets

Call the chosen stopping rule $`G`$. If all inspections are selected in advance, the minimum is

```math
B_G=\min_{S\subseteq D}\lbrace |S|:\ \forall X\subseteq S,\ G(X,D\setminus S)\rbrace.
```

Choose the smallest batch that works however its results turn out. With adaptation, stop at cost zero whenever $`G`$ holds. Otherwise

```math
V_G(X,U)=1+\min_{i\in U}\max\bigl(V_G(X,U\setminus\lbrace i\rbrace),V_G(X\cup\lbrace i\rbrace,U\setminus\lbrace i\rbrace)\bigr).
```

One visit is paid now. Choose the site whose worse outcome leaves the least further work. Induction on the number of uninspected sites proves optimality because any policy has a first inspection and both results must be covered. The initial value cannot exceed the fixed budget. The search has at most $`3^{|D|}`$ observation states before accounting for the cost of evaluating a stopping rule. The implementation is intended for small instances.

**Identification by a fixed batch.** Call a site pivotal if changing only that site can change some query answer. Every fixed identifying batch must include it, because the two worlds otherwise appear identical. Conversely, worlds agreeing on all pivotal sites can be joined by flipping nonpivotal sites one at a time. No answer changes. Thus the pivotal sites are the unique smallest identifying batch.

### Durable sufficiency as a hitting set

Call a residual set $`U`$ dangerous if *some* assignment outside it leaves current sufficiency false. Keep only the inclusion-minimal dangerous sets in a family $`\mathcal H_k`$. Then

```math
B_{\mathrm{durable}}=\min\lbrace |S|: S\subseteq D,\ \forall U\in\mathcal H_k,\ S\cap U\ne\varnothing\rbrace.
```

**Proof.** If a dangerous set misses the batch, reveal the batch and then all other sites outside that set according to its bad assignment. Current sufficiency fails. Conversely any failure after the batch leaves a dangerous set disjoint from it, containing a minimal one by finiteness. This proves both directions. The minimal set need not be dangerous under the same outside assignment as its superset. The quantifier over all outcomes is essential.

For $`k\ge2`$ a failure needs at least $`k`$ uninspected sites by the distinct gateway argument of Phase 4C. This justifies one shortcut in the solver. The solver also drops fixed answers and keeps one query per known-open component for $`k\ge2`$. Duplicates must agree by pair checks. Fixed answers and these equalities persist as more sites are revealed.

## 3. A visit can expose a conflict

A known-open centre touches $`m`$ hidden targets, each with a private known-open leaf. Query the centre and leaves. Each leaf reports one target bit. The centre is their Boolean OR. With $`u`$ remaining unknown bits and no positive observation, a yes at the centre and no at all remaining leaves is a minimal conflict of size $`u+1`$. Every contradiction is either this type, a fixed-coordinate mistake, or a positive leaf with a negative centre. An observed positive fixes the centre to yes.

For $`k\ge2`$ write $`b=\max(0,m-k+1)`$. Both fixed and adaptive current and durable costs equal $`b`$. On the all-closed branch at least $`b`$ must be inspected, and any $`b`$ suffice. Exact identification costs $`m`$ since the leaves report all the bits.

**Add a spare target** touching only the centre. As long as it remains free, any positive centre can be explained even when every leaf is negative. The only constraints are leaf-to-centre implications, so the current budget is zero. Finding the spare closed restores the original conflict. Durable cost remains $`b`$ even adaptively, since on an all-closed branch we must allow a later closed spare. Identification costs $`m+1`$ in the worst case. With every target closed, flipping any one changes an answer.

This is a failure of monotonicity of the stopping property. The set of possible worlds still shrinks with each observation.

## 4. A switch where choosing the next site matters

Take two banks $`A,B`$ of $`m`$ hidden targets each with their own known-open query leaves. Connect a known-open query centre to every target in $`A`$. A hidden non-target switch touches the centre, all leaves of $`A`$ and every target of $`B`$. There are no other edges.

- Switch closed. The first bank is the star above. The second bank simply reports its bits.
- Switch open. The centre and first bank's leaves agree. Their common answer is the OR of both banks. The second bank's leaves still report their own bits.

For $`2\le k\le m`$ and $`b=m-k+1`$, the durable costs are

```math
B_{\mathrm{durable}}=2b,\qquad V_{\mathrm{durable}}(\varnothing,D)=b+1.
```

**Fixed lower bound.** Any $`k`$ targets in the first bank can be left as a failing star by closing everything else hidden. Any $`k`$ in the second can do the same by opening the switch and closing all other targets. A batch must hit every such subset in each bank, requiring at least $`b`$ per bank.

**Fixed upper bound.** Inspect $`b`$ per bank. At any later stage at most $`k-1`$ targets per bank remain. For a known switch the two descriptions above suffice. In the open case the unreported first-bank targets can serve as a spare, fix the centre positive, or all be closed. None creates a larger conflict. For an unknown switch consider the first bank.

- If an inspected first target is open, the centre is fixed positive. Leaves of known-closed first targets all equal the switch. The remaining first leaves equal the switch OR their own free bit. These are equality, fixed or pair implication constraints. The second leaves are independent of them.
- If no first target is known open and some remain hidden, the centre equals the OR of the remaining first leaves. All leaves at inspected closed first targets agree. If any such leaf is required positive, all first leaves and the centre must be positive, realised by opening the switch and one free first target. With no such requirement take the switch closed. This leaves the OR of at most $`k-1`$ free first leaves, while second leaves can be chosen independently.
- If all first targets are closed, all first leaves agree with the centre. Their common yes requires at least one positive second target. A common no is always possible by closing the switch. Apart from fixed values and equalities, any contradiction therefore uses at most one common yes and $`k-1`$ second negatives.

**Adaptive bound.** Inspect the switch first and then $`b`$ targets in the relevant bank. For necessity, answer every target inspection with closed. If the policy stops without inspecting the switch it must have inspected at least $`b`$ in each bank, or a later switch outcome and additional closures can expose a failing star. If it inspects the switch, the closed branch requires at least $`b`$ first-bank inspections in total. Either way the worst case costs at least $`b+1`$.

For pairs the fixed budget is $`2m-2`$ and the adaptive budget is $`m`$. The ratio approaches two in this family. This gives no universal upper bound on the gain from adaptation.

**Exact identification.** Take the switch closed, every first target closed and one second target open. Flipping any individual target changes its leaf. Flipping the switch changes the centre. A correct policy must inspect all $`2m+1`$ sites in this world.

## 5. When adaptation cannot help

Exploratory extension after the planned examples. Given a finite $`k`$-uniform hypergraph with $`k\ge2`$, use a hidden target for each vertex. Give each target a private query leaf. For each hyperedge add a known-open query adjacent exactly to that edge's targets. The answer is their OR.

Both fixed and adaptive budgets for current or durable sufficiency equal the minimum number of vertices meeting every edge.

**Necessity.** Along the all-closed transcript, any untouched edge gives a minimal conflict consisting of its positive OR and its $`k`$ negative leaves. All other queries can be omitted. Hence even an adaptive policy must meet every edge.

**Sufficiency.** Once a hitting set has been inspected, each nonfixed query is the OR of at most $`k-1`$ remaining bits. If negative answers force some positive query to fail, each of its bits is covered by a negative query. Pick one such negative per bit. This gives a contradiction of size at most $`k`$. If no positive is blocked, turn on every bit outside all negative neighbourhoods. All requested answers then hold together. The argument survives further observations.

At order two this construction transfers ordinary minimum vertex cover exactly to all four consistency budgets. It establishes NP-hardness for computing these optima on general instances. The result does not classify membership in a complexity class or claim that checking a single proposal is hard.

