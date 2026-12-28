# Phase 4C | How many answers must agree at once?

[Mathematical arguments](THEORY.md) · [Test plan](PROTOCOL.md) · [Solver](hierarchy.py) · [Graph counts](results.txt) · [Tests](test_hierarchy.py)

**Pairs can miss a contradiction. So can triples, and so can every other fixed group size on sufficiently large networks.** For a particular network there is a way to determine which group sizes are safe. This phase studies undirected paths through sites whose open or closed status may be missing. It makes no inference about actual service availability.

## Four answers that fool every triple

A central site has three routes to a target. Each route goes through a separate hidden gateway, which is itself a possible target. Each gateway also serves one private leaf site. The proposed answers say the centre connects but none of the three leaves does.

- Check just the leaves. Closing every gateway works.
- Check the centre and any two leaves. Opening only the third gateway works.
- Check all four. Every way to connect the centre also connects a leaf. No explanation works.

This example uses seven vertices. The general argument in [Section 3](THEORY.md#3-an-exact-graph-criterion-for-every-order) identifies the same structure around any connected region, even when gateways link to each other.

## What changes when intermediate answers disappear?

Imagine four yes/no switches. A dashboard displays each switch and a running answer to “has any switch so far been turned on?” Each step can be verified using three entries. Hide all intermediate running answers and leave the final answer visible. “At least one switch is on” now conflicts with four off readings, yet any four of these five statements can coexist. [Section 2](THEORY.md#2-exact-orders-on-a-fixed-instance) realises exactly this dashboard as an undirected network. The gap can grow without limit.

For a single proposed map, use the cheaper [Phase 4A feasibility check](../phase4a/MANUSCRIPT.md). Computing the required order asks a harder question about every possible proposal.

## Results

The [plan](https://github.com/Grolds-Code/Topological-Inference/commit/59efe91eccf93130d968bdb92b5e6a5746436710) preceded the Phase 4C runs. No prespecified comparison disagreed.

| Vertices | Graph classes | Can defeat pair checks | Can defeat triple checks |
|---|---:|---:|---:|
| 1–4 | 18 | 0 | 0 |
| 5 | 34 | 2 | 0 |
| 6 | 156 | 36 | 0 |
| 7 | 1,044 | 557 | 4 |

Each entry counts graph shapes admitting **some** choice of roles, targets and queries. These are not failure rates. The four triple failures are included among the 557 pair failures. All four have the same seven-site construction with different edges among the three gateways. The vertex bound precludes failure of order four on seven or fewer sites.

[Verification](verify.py) reuses Phase 4B's graph representatives and connected-component partitions. It compares the new graph criterion with explicit possible worlds and their projections. It checks every partial pattern on representatives of known-open components. Queries in one component duplicate one answer, so a disagreement is already visible to a pair. Fewer than three potentially variable components cannot fail at order two or higher. With fewer than two hidden sites the possible answers form a chain of at most two patterns, distinguished by unary restrictions and pair equalities. Fixed-closed sites are covered by induced deletions. The partition counts in the output precede that inheritance. Each reported positive graph witness is checked by opening the gateways in all combinations.

The fixed-instance comparison used 47,240 configurations across graph representatives through four vertices, then 1,000 seeded instances on five to ten vertices. It compared both orders against literal projection checks. Structured tests extend the gateway construction to eight gateways and the running-answer example to seven switches.

**Exploratory tree addendum.** The [pruning argument](THEORY.md#4-trees-and-the-limits-of-a-forbidden-list) followed the primary results. A separate [test](trees.py) compared it with the general criterion on all 25 tree classes through seven vertices and 12 larger two-hub examples. All 162 single deletions from those examples removed the obstruction at the tested order. [Recorded counts](trees.txt). The proof, rather than finite enumeration, addresses arbitrary lengths.

## Reproduce

Run from the repository's python directory. Python 3.12, standard library only.

~~~sh
python -m unittest -v phase4c.test_hierarchy
python -m phase4c.verify
python -m phase4c.trees
~~~

Compare the last two outputs with results.txt and trees.txt. The two enumeration programs depend on phase4b.audit. The solver itself stands alone.

~~~python
from phase4c.hierarchy import network, orders, obstruction, tree_order

g = network(7, [(0, 1), (0, 2), (0, 3), (1, 4), (2, 5), (3, 6)])
p = {0, 4, 5, 6}
d = {1, 2, 3}
print(orders(g, p, d, d, p))  # (4, 4) for these fixed labels
print(obstruction(g, 3))       # core, leaves and corresponding gateways
print(tree_order(g))           # 4, allowing arbitrary labels and targets
~~~

## Prior work and limits

- [Gottlob, On Minimal Constraint Networks](https://arxiv.org/abs/1103.1604) studies equivalent bounded-arity networks. The full-order question is a special case of relation decomposition. General complexity results do not transfer automatically to this graph representation.
- [Vilmin, Algorithms on closure systems and their representations](https://simvil.github.io/files/soutenance-handout.pdf#page=39) discusses minimal generators and the Carathéodory number. After fixed coordinates are removed, feasible negative sets are intersection closed. The partial-order calculation counts a nontrivial minimal forcing premise plus its consequence, with order one as the floor. The full-order calculation can be smaller.
- [New Width Parameters for Independent Set](https://arxiv.org/abs/2302.10643) studies one-sided induced matchings across cuts. The gateway edges have a related asymmetry. Here a connected core must touch all gateways and avoid all leaves. No optimisation over decomposition trees is involved.

The literature check was targeted. No priority claim is made. The graph characterisation, separation and tree arguments await independent review. No geographic dataset, clinical decision or deployment was evaluated in this phase.
