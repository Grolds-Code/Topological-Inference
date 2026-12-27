# When pairwise checks miss impossible spatial connectivity maps

Grold Otieno Mboya · Working methods manuscript · 27 December 2026  
Internal computational audit, pending author and independent review

## Abstract

Can one assignment of missing locations' binary states explain a map of connectivity answers? We study a known undirected graph with fixed targets and arbitrary states on a known set of hidden vertices. We characterise attainable answer vectors by excluding the hidden neighbours of retained components required to fail. The resulting implications can have arbitrarily many alternatives. We compare a matching-based pairwise test with full feasibility and an independent mixed-integer formulation. Of 35,051 nonempty simulated fields on historical Kenyan ward graphs, 208 had incompatible answers after individually impossible predictions were corrected. A pairwise check detected 204. In the remaining four, every pair could coexist but a triple could not. Across the 208 fields, minimum repair required 307 changes for pairwise consistency and 313 for full feasibility. The latter eliminated only five errors on balance under the specified tie rule. These results separate the logical strength of a consistency requirement from its predictive value.

## 1. Question and context

Suppose two routes from an interior site to a target pass through separate locations whose status is missing. A claim that the site connects may require at least one of two other sites to connect. Checking either of those other sites separately can miss the contradiction in declaring both disconnected.

We study a problem of partial identification in the sense of [Manski](https://doi.org/10.1016/j.ijar.2004.10.006). Inference from observed reachability has precedent in [network state reconstruction](https://arxiv.org/abs/2012.03413). Here the object to repair is a vector of answers. The hidden states serve as witnesses. Many witnesses can yield the same answers. The [priority review](REVIEW.md) distinguishes this problem from estimating the most likely failed vertices.

## 2. Model and identification

Let $`G=(V,E)`$ be a finite, simple, undirected graph. Remove the known closed vertices. The known open vertices form $`P`$, the hidden vertices form $`D`$, the target set is $`B`$ and the queried starts form $`Q\subseteq P`$. Every choice $`X\subseteq D`$ of hidden vertices to open is allowed. Write $`R(X)`$ for the starts in $`Q`$ connected in $`G[P\cup X]`$ to an open target. Zero-length paths count. The complete collection of possible yes sets is

```math
\mathcal F=\lbrace R(X)\mid X\subseteq D\rbrace.
```

Each member of this family is one map of answers that can all be true at the same time.

**Marginal bounds.** Increasing the open set can only add paths. Consequently,

```math
L=R(\varnothing)\subseteq R(X)\subseteq R(D)=U,
\qquad m=|U\setminus L|.
```

The number $`m`$ counts answers that change between closing and opening all hidden vertices. Exact recovery for every possible completion holds precisely when $`L=U`$. Against the two extremes, the total number of errors of any fixed prediction is at least $`m`$. One of them must therefore cause at least $`\lceil m/2\rceil`$ errors. Choosing the entire map $`L`$ or $`U`$ with equal probability gives exactly $`m/2`$ expected errors for any truth fixed before the draw. This is a per-field worst-case result. Shared masks prevent adding these bounds as if each field had an independently chosen truth.

**Projection.** Let $`H`$ be the predicted yes set and let $`d`$ count answers on which two maps disagree. For every attainable $`A`$,

```math
Q_0=L\cup(H\cap U),
\qquad
d(H,A)=d(H,Q_0)+d(Q_0,A).
```

First keep all certain yes answers and remove impossible ones. That step fixes exactly the first term. Any disagreement that remains lies among ambiguous starts. All later comparisons start from $`Q_0`$.

## 3. From pairs to arbitrary conflicts

**Common-completion criterion.** Let $`Y`$ be the starts that must succeed and $`N`$ those that must fail. Write $`C`$ for the union of the components of $`G[P]`$ meeting $`N`$, and $`X_0`$ for the hidden vertices with no neighbour in $`C`$. A common completion exists exactly when

```math
C\cap B=\varnothing
\quad\text{and}\quad
Y\subseteq R(X_0).
```

The first condition rules out an already open route for any required failure. The second checks whether the required successes survive when every hidden neighbour of the forbidden region stays closed.

*Proof.* A target in $`C`$ forces a required negative to succeed. In a feasible completion no successful path can touch $`C`$ or an open hidden neighbour of $`C`$. Otherwise the negative start reaches that path and hence its target. Thus every required successful path survives when all those neighbours are removed and all other unknowns opened. Conversely this choice isolates $`C`$ from all remaining open vertices and retains the stipulated successful paths. Two graph traversals and an adjacency scan suffice with adjacency lists. The dense reference implementation incurs additional matrix costs.

**Implications.** For every $`N`$ disjoint from $`L`$, the set $`R(X_0)`$ is the greatest attainable yes set avoiding $`N`$, by the same argument. For each start $`s`$ outside this greatest set, a yes at $`s`$ requires at least one yes in $`N`$. For empty $`N`$ this prohibits $`s`$. Together with the forced positives $`L`$, these clauses characterise $`F`$. Indeed, take $`N`$ to be the complement in $`Q`$ of a proposed yes set. If no clause is violated, the criterion supplies a witness. The clauses have at most one negative literal, the dual-Horn form. Unions of attainable yes sets are therefore attainable, although naively taking unions of hidden assignments can open unintended paths. This argument uses an implicit test and does not require constructing a potentially exponential clause list.

**Pairwise relaxation.** Once individual bounds hold, two yes answers can both occur in $`U`$, and two no answers in $`L`$. The only possible pair conflict has a proposed yes $`s`$ forcing a proposed no $`t`$ to succeed. For every proposed no, run the criterion with that singleton as the forbidden set. Draw edges from proposed positives to negatives they force. Any repair satisfying all pair implications must cover these edges with changed coordinates.

Conversely keep all answers outside a minimum vertex cover. Close the kept positives upward under all valid singleton implications, including forced positives. No kept negative is reached because implications are transitive and every violated pair was covered. Set the remaining coordinates to no. This yields a pairwise-consistent extension with at most the cover size in edits. Bipartite matching gives the exact pairwise cost by Kőnig's theorem, adapting the [violation graph method](https://cs-people.bu.edu/sofya/sublinear-course/slides/Sublinear25-lec19.pdf). Equal optimal costs do not imply that every pairwise optimum is realisable.

**No fixed order suffices in general.** Connect one open start and one open target through $`k`$ parallel paths, each with its own hidden internal vertex. Attach a separate open queried leaf to each hidden vertex. Predict yes for the start and no for all $`k`$ leaves. Opening any path connects its leaf. Removing the yes requirement permits closing all paths. Removing any one no requirement permits opening just its corresponding path. This is a minimal conflict of size $`k+1`$. The construction establishes possibility on general graphs, without implying high prevalence on geographical graphs.

## 4. Optimisation and checks

The decision version asks whether some $`X`$ produces at most $`b`$ discrepancies. An assignment can be checked by traversal. For Set Cover with $`r`$ sets covering the universe, connect each hidden set vertex to a single open target and a private open leaf predicted no. Give each element $`r+1`$ open queried copies predicted yes and join each to exactly its containing sets. The loss equals the number of opened sets plus $`r+1`$ times the uncovered element count. Opening all sets costs $`r`$, so an optimum must cover the universe. This proves NP-completeness on general graphs via the standard [Set Covering problem](https://people.seas.harvard.edu/~madhusudan/courses/Fall2020/Lectures/L19-after.pdf). It does not establish hardness for this specific spatial construction.

For an independent optimisation check we use a rooted flow model. Add a source with arcs to all possible targets. Each selected vertex consumes one unit of flow. Original edges are bidirected. Flow is nonnegative and bounded by the number of vertices times each endpoint's binary selection indicator, except the source is always available. Require all known open targets selected and force each selected vertex's retained open neighbours selected. Minimise disagreements with $`Q_0`$ on queried vertices.

Every feasible completion selects precisely its target-reaching open vertices and admits this flow along a rooted spanning tree after adding the source. Conversely open exactly the selected hidden vertices. Conservation forces every selected vertex to have a path from the source. Every open target is selected. Propagation to known open neighbours and the choice of hidden states ensure no unselected vertex reaches a target. The model therefore optimises over exactly the attainable answers. The solver was asked for a zero relative gap. Numerical optimisation supports the comparison, while the equivalence rests on the proof.

## 5. Data and design

The [Phase 3N source manifest](../phase3n/sources.json) pins the 2020 facility register mirror and ward reference points. Of 12,394 facility records, 11,761 linked uniquely by normalised county and ward key. After coordinate and flag filtering, 1,388 ward points covered 47 counties. A ward was positive for a schedule if any linked record reported yes. Four flags concerned whole-day, holiday, weekend and late-night availability.

Each county graph uses the undirected union of three-nearest-neighbour links and a minimum spanning tree in great-circle distance. Targets are original convex-hull vertices. In each of 100 uniform and 100 clustered draws per county, hide the smaller of $`\lfloor 0.30n\rfloor`$ or $`n-6`$ wards. Clustered draws take the nearest wards to a random vertex including itself. Rebuild on survivors with surviving targets. Query positive retained starts interior to both hulls. Each nonempty county, draw and schedule is a field. Evaluate against unmasked original connectivity. The graph is a constructed reference, without verified referral or patient routes.

The [audit plan](PROTOCOL.md) specified replay of all 208 previously identified conflicts, not fresh discovery across the full sample. Full-sample denominators come from [Phase 3O](../phase3o/joint.txt). The matching cost comparison and exhaustive enumeration of the four exceptions were added during analysis. Input preparation and mask generation are shared. The algorithm comparison is internal, with no external replication or independent population.

## 6. Results

Of 299,535 repeated starts in 35,051 fields, 66,651 were ambiguous. Marginal correction left 208 infeasible fields (0.59%). None was explained by assigning different answers to starts in the same retained open component. A single positive-negative pair witnessed 204 conflicts. The remaining four required a triple. Counting each county, schedule and exact deletion set once left 186 distinct incompatible cases, including all four triples.

| County | Draw, zero-based | Schedule | Assignments checked | Joint edits | Errors before → after |
|---|---:|---|---:|---:|---:|
| Kisumu | 33 | Late night | 512 | 1 | 3 → 4 |
| Machakos | 70 | Whole day | 2,048 | 1 | 2 → 3 |
| Machakos | 78 | Whole day | 2,048 | 1 | 2 → 3 |
| Nandi | 71 | Public holidays | 256 | 2 | 2 → 0 |

All four occurred under uniform deletion. In every row, explicit enumeration confirmed that every proposed pair occurred in some completion, yet no completion realised the reported triple. The Kisumu example asks for start 4 to connect and starts 12 and 29 to fail, using local input indices. Its 512 assignments permit each pair separately. Both negatives together block the required success.

The flow optimum agreed with the existing exact solver in all 208 cases. Pairwise costs totalled 307 versus 313 for full repair. Five fields accounted for the gap. The fifth, Machakos late-night draw 18, already contained a pair conflict but needed three full edits against a pairwise lower bound of two.

The [original rule](../phase3p/PROTOCOL.md) prefers fewer yes answers, then lexicographic order. Full repair corrected 159 errors and introduced 154. In 66 fields every minimum repair worsened accuracy. In the four triple-only fields the chosen repairs together increased errors from nine to ten. The costs of consistency and predictive errors are different objectives.

## 7. Interpretation

The practical finding is the small incremental yield of full consistency over a strong pairwise screen in these data. The mathematical finding is that pairwise sufficiency cannot be guaranteed, even when each proposed answer has sharp marginal support. If consistency is a contractual requirement, verify a common completion. If predicting truth is the objective, additional measurements may be preferable to an unexplained change in the prediction.

Repeated masks share locations and flags. Synthetic removal differs from real registry omissions. Results depend on the neighbourhood rule and target definition. The four triple examples support a logical counterexample, not an estimate of population frequency. No theorem priority, speed advantage, health impact or field effectiveness is claimed.

**Data, software and disclosure.** See the [replication guide](README.md) and [reference comparison](REVIEW.md). This AI-assisted draft awaits author verification, independent mathematical review, input permissions review and complete journal-format references before submission.

## Subsequent structural analysis

The [Phase 4B supplement](../phase4b/README.md) examines every nonempty field and extends the analysis to a second geographic dataset. Its [candidate forbidden-subgraph theorem](../phase4b/THEORY.md) concerns arbitrary labels and targets, including hidden targets. This exploratory extension awaits independent review. The [prior-art addendum](../phase4b/PRIOR_ART.md) explains the established connection to 2-decomposability and finite topologies.
