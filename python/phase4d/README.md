# Phase 4D | Which sites should we verify?

[Derivations](THEORY.md) · [Python solver](design.py) · [Examples](examples.py) · [Internal plan](PROTOCOL.md) · [All budgets](results.txt)

**In one network with nine hidden sites, four adaptive visits guarantee reliable pair checks through every later update. A preselected batch needs six visits. Knowing every answer needs nine.** These are worst-case optima for a constructed example, not field estimates.

Here reliable pair checks mean that any proposed partial map passing all singleton and pair checks can be explained by one assignment of the remaining unknowns. Several explanations can still be possible. If the aim is simply to check whether one given proposal can be explained, use the [Phase 4A feasibility test](../phase4a/MANUSCRIPT.md) directly. That needs no additional observations.

## A policy you can follow

In the four-per-bank [switch example](THEORY.md#4-a-switch-where-choosing-the-next-site-matters), sites 1–4 and 5–8 are two banks of hidden targets. Site 0 is a hidden junction. There are nine other sites with known-open status where we ask reachability questions.

1. Inspect site 0.
2. If closed, inspect sites 1, 2 and 3. If open, inspect sites 5, 6 and 7.
3. In either branch a positive target in the chosen bank allows early stopping. Otherwise finish the three visits. At most one gateway in the relevant bank remains unknown.

If the visits must be booked together, select sites 1, 2, 3, 5, 6 and 7. The switch tells us which bank matters. It is valuable when a later decision can depend on its state.

| Guarantee for this example | Preselected visits | Adaptive visits |
|---|---:|---:|
| Pairs suffice when we stop | 3 | 3 |
| Pairs still suffice after every later update | 6 | 4 |
| All query answers are determined | 9 | 9 |

[Replay](replay.txt) checked all 512 hidden assignments and built all 19,683 partial observation states. It tested the returned policies against explicit worlds and excluded smaller budgets using bounded-depth search. It uses the Phase 4B intersection theorem for pair sufficiency. The smaller cases below also check literal projections independently of that theorem.

## Why checking more can change the guarantee

Suppose a centre can reach two hidden targets, each with a private leaf. A third hidden target serves only the centre. The third target can explain a successful centre even if both leaves fail. If it is found closed, that explanation disappears. Now each pair in this proposal still works alone, but all three answers together are impossible. This is why a batch that works today can fail after another result arrives.

The [hitting-set argument](THEORY.md#2-minimum-budgets) identifies the residual groups of sites where an update can expose a conflict. A durable batch must inspect at least one site in each group. The [incidence construction](THEORY.md#5-when-adaptation-cannot-help) also gives a class where no adaptive strategy can beat the best fixed batch.

## Verification record

The [plan commit](https://github.com/Grolds-Code/Topological-Inference/commit/bc65d0c718971cd3932567b2b4dd47119609f4a9) preceded the runs. All six cost comparisons matched the explicit-world reference on each case in [checks.txt](checks.txt). This includes ordered comparisons at the two check orders for the structured cases.

| Cases | Number | Insufficient initially | Insufficient now or under some update |
|---|---:|---:|---:|
| All roles and targets through four vertices, one representative per graph | 47,240 | 0 | 0 |
| Seeded graphs with five to ten vertices | 1,000 | 2 | 3 |
| Constructed families, sizes two and three, orders two and three | 12 | 6 | 9 |

Four vertices cannot expose a pair failure. These cases exercise identification, fixed answers, duplicates, zero budgets and input roles. Only three seeded cases needed any durable pair verification. Consequently the positive cases rely heavily on deliberate constructions. These counts have no interpretation as real-world frequencies.

The [reference](check.py) merges open components in each world, enumerates minimal missing answer patterns and compares batch optima. It replays every adaptive plan and rejects the possibility of a shorter one. The [additional four-per-bank replay](replay.py) and [incidence tests](test_design.py) are follow-ups. The latter cover all 64 simple labelled graphs and all 16 three-uniform hypergraphs on four vertices. The solver and reference share the graph inputs and examples. This is an internal cross-check, without independent external review.

## Run from the repository's python directory

Python 3.12, standard library only. Keep the sibling phase4b and phase4c packages.

~~~sh
python -m unittest -v phase4d.test_design
python -m phase4d.examples
python -m phase4d.check
python -m phase4d.replay
~~~

Compare the final three outputs with results.txt, checks.txt and replay.txt respectively.

~~~python
from phase4d.examples import switch

study = switch(4)
print(study.fixed('durable'))           # (1, 2, 3, 5, 6, 7)
depth, policy = study.adaptive('durable')
print(depth, policy[0])                # 4 0
~~~

For other inputs use phase4c.hierarchy.network and pass its output to Design(adj, p, d, targets, q, k=2). The goal names are now, durable and truth. Each policy node is a triple containing the site, the closed branch and the open branch. None means stop. The solver is exponential, assumes precise observations, fixes the query set and ignores travel, unequal costs, mistaken reports and changing networks. No geographic data or operational deployments were evaluated.

## Context

[Recursive Backdoors for SAT](https://arxiv.org/abs/2102.04707) discusses the related idea of assigning selected variables so every outcome lands in a tractable class. Our target property concerns projection consistency and may disappear under additional observations. Our adaptive cost counts every inspection along the path. [Karp's reducibility paper](https://www.cs.umd.edu/~gasarch/BLOGPAPERS/Karp.pdf) supplies the classical node-cover hardness used in Section 5. These are points of comparison. No literature priority is claimed.
