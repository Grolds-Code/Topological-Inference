# Which reachability answers survive one erroneous reading?

[Phase 4F results](README.md) · [Implementation](robust.py) · [Direct enumeration](test_robust.py)

## 1. What a certificate says

A fixed simple undirected graph has trusted open sites $`P`$, hidden sites $`D`$, trusted closed sites elsewhere, fixed target set $`T`$ and fixed queries $`Q\subseteq P`$. An answer is yes if an open path reaches an open target. The path can have zero edges. The true hidden states and the true graph do not change during inspection. Every assignment of the hidden bits is allowed initially.

For transcript $`h`$ let $`\mathcal W(h)`$ contain all worlds agreeing with the graph uncertainty model and disagreeing with at most one reading. Every repeated reading counts separately. Let $`R(w)`$ be the successful queries in world $`w`$. For nonempty $`\mathcal W(h)`$ set

```math
L(h)=\bigcap_{w\in\mathcal W(h)}R(w),\qquad
U(h)=\bigcup_{w\in\mathcal W(h)}R(w).
```

A query in $`L`$ is certainly yes. A query outside $`U`$ is certainly no. Every other query admits both outcomes. These are exact **individual** bounds. Different queries may need different worlds to realise their extremes.

For any feasible extension $`h'`$ of $`h`$ under the same total error allowance,

```math
L(h)\subseteq L(h')\subseteq U(h')\subseteq U(h).
```

The new worlds form a subset of the old ones. A certified individual answer therefore survives every feasible update. This differs from the [pair sufficiency property](../phase4e/README.md), which can be lost when evidence arrives. A contradictory transcript must trigger model review. Never infer certainty from an empty family.

## 2. Reducing the number of hidden assignments

For site $`i`$ write $`a_i,b_i`$ for the counts of closed and open reports. Take its majority as the default. A tie leaves the site free, including sites with no readings. The smallest total error count and the extra cost of reversing a strict majority are

```math
e=\sum_i\min(a_i,b_i),\qquad c_i=|a_i-b_i|.
```

Each bit choice incurs exactly the number of opposite reports, so the costs add. If $`e>1`$ the transcript is impossible under this contract. If $`e=1`$, only the tied bits remain free. If $`e=0`$, at most one singly read site can be reversed. For example, two matching reports force the site. One open and one closed report spend the error allowance but leave that site undecided. A third report then decides it.

Opening a site can only add reachable queries. To find certain yes answers, close all free sites, first keep the defaults and then try reversing each eligible positive separately. Intersect the successes. A reversal from closed to open could not remove another success. For possible yes answers open all free sites and instead try reversing each eligible negative, taking unions. These extremal tests are feasible worlds, and monotonicity covers every other world. With $`s`$ singly read sites, at most $`s+2`$ fixed-status graph evaluations are required for each model.

## 3. One simultaneous edge error

The local model permits the original graph, deletion of any one edge, or addition of any one nonedge whose endpoints have distance two in the original graph before status filtering. A deletion and an addition together would exceed this budget. The unrestricted variant permits any one nonedge addition instead of restricting distance. The label error can occur simultaneously and independently of which edge is changed. No probabilities are assigned.

**Certain yes.** On the open graph, attach an auxiliary root to each open target by a protected edge. Consider the connected component of the root. A site loses its last route under one deletion exactly when a deletable bridge separates it from the root. In a depth-first traversal, the subtree of a child $`v`$ of $`u`$ is separated by their edge when

```math
\operatorname{low}(v)>\operatorname{discovery}(u).
```

The left side is the earliest discovery index reachable down that subtree and back along one non-tree edge, allowing no back edge as well. The inequality means there is no other route out. Remove the union of all such downstream subtrees from the originally reachable sites, excluding bridges on protected root edges from the test. Each excluded site has an actual single-edge witness. The remaining sites survive every one-edge deletion. Adding edges cannot threaten a yes. This uses the classical [bridge algorithm](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1974/Archive/ERL-m-427.pdf).

**Possible yes.** Let $`C`$ be all open sites already reaching a target. With one addition, an originally disconnected open component can succeed exactly when an allowed new edge connects it directly to $`C`$. Collect all eligible opposite endpoints, then flood from them using original open edges only. This union is exact pointwise. Flooding through the added edges recursively could spend more than one edit. If arbitrary single additions are allowed and any target is open, every open query is individually possible. Otherwise no route to an open target exists.

The solver precomputes distance-two candidates using integer masks. It never enumerates all hidden assignments or all graph variants in the replay. Mask costs depend on graph size and the bridge traversal uses recursive Python calls. Large or deep graphs require separate performance testing.

## 4. Why five readings can reproduce two truthful inspections

Assume at most one wrong response in the entire session. To simulate a deterministic policy making $`b\ge1`$ noiseless single-site inspections, request each reading twice until a disagreement appears. Resolve that disagreement with a third response. The error is now spent, so single readings suffice thereafter.

If the first disagreement occurs at step $`j`$, the total readings needed are

```math
2(j-1)+3+(b-j)=b+j+1\le 2b+1.
```

With no disagreement, only $`2b`$ are needed. Every decision passed to the original policy is truthful under this contract, so even the adaptive sequence of selected sites is reproduced.

**Sharp worst-case overhead for recovering independent bits.** Consider $`b`$ independent target bits, each adjacent only to its own open query. Recovering all answers requires knowing all bits. On a truthful transcript each bit needs at least two readings. Otherwise flipping that bit can explain the same transcript with at most one error. If a policy always finished within $`2b`$ readings, a truthful run would read every bit exactly twice. Reverse its last response. Earlier decisions remain identical, and now either reading of the final bit could be the sole error. No decision can be correct in both worlds. Thus $`2b+1`$ is sometimes necessary. This does not establish optimality of our geographic ranking.

**Connection to the replay.** For $`b=2`$, two confirmed sites are guaranteed within five readings. If the clean fifth reading concerns a fresh site, either value remains possible because a single reading can be wrong. If it repeats an already settled site it adds no information. After a disagreement, extra truthful observations may improve coverage. Hence the clean run attains the least coverage over the six tested error positions, including no error, for the confirmation policy. This argument concerns the same underlying field across those runs. It is not a worst case over all possible underlying fields.

## 5. What breaks the argument

Two matching erroneous responses can make the wrong answer look certain. Rechecking a stale database twice could do exactly that. These results require an explicit bound on individual report errors. They give no protection against common-source mistakes, errors among the trusted retained labels, changed targets, directed travel, simultaneous insertion and deletion or a changing network. Independent observations alone would not guarantee a hard one-error budget.

