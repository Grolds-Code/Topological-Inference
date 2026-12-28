# When can we trust pairwise checks?

[Proofs and graph diagrams](THEORY.md) · [Proof audit and sharp size bounds](AUDIT.md) · [Prior art](PRIOR_ART.md) · [Locked plan](PROTOCOL.md) · [Classifier](boundary.py) · [Field witnesses](witnesses.csv)

**In 607 of 35,051 Kenyan fields, some individually and pairwise plausible answer vector was impossible. The actual reconstruction produced such a vector four times.** A new geographic comparison found two more examples in North Carolina. This is a mathematical property of a constructed network, not evidence of an error in a facility register.

A field has a graph, open and closed sites, known locations with unknown binary states, starts and targets. One assignment of the unknowns must explain every answer. For example, a positive start may have two possible routes, each passing a different negative start's only gateway. A route can avoid either gateway alone but cannot avoid both.

## Two different tests

**For a specific instance**, determine all other answers forced by each possible positive. Check whether that smallest implied set can itself be realised. If any such set fails, it is a concrete prediction passing every pair check that no completion can explain. The graph implementation needs a number of traversals linear in the number of ambiguous query components.

**For every possible labelling of a graph**, the proposed boundary is the absence of three induced shapes. All three permit one positive and two negative answers that cannot coexist. This stronger result arose during the audit, after the protocol was locked. The proof assumes free choice of targets including hidden vertices. It awaits independent review.

![Three forbidden configurations under arbitrary labels and target choices](obstructions.svg)

The universal test is a structural description. Finding one of these shapes does not invalidate a particular prediction. Use the fixed-instance test or check a concrete vector directly.

## Geographic replication

| Data and mask | Nonempty fields | Any ambiguous answer | Pair checks insufficient for some vector | Actual pair conflict | Actual conflict missed by pairs |
|---|---:|---:|---:|---:|---:|
| Kenya, uniform | 17,616 | 11,488 | 562 | 173 | 4 |
| Kenya, clustered | 17,435 | 6,600 | 45 | 31 | 0 |
| North Carolina, uniform | 200 | 189 | 64 | 22 | 2 |
| North Carolina, clustered | 200 | 195 | 6 | 1 | 0 |

The structural column intersects the last two columns. In Kenya the 607 structural failures comprise 591 realised answers that were feasible, 12 with a pair conflict and four with a conflict missed by pairs. Counting each area, label and exact hidden set once gives 575 structural failures in 21,596 Kenyan fields and 68 in 306 North Carolina fields. All 208 affected Kenya field IDs and conflict types match [Phase 4A](../phase4a/conflicts.csv).

Both NC exceptions occurred for the BIR79 birth-count flag in uniform draws 28 and 46. With 30 hidden sites, direct enumeration would require over a billion assignments per draw. The separate [flow check](confirm.py) used the original set-based floods and certified all proposed positives jointly with each single negative, all negatives together, and impossibility of the full vector. Minimum full repair was one and two edits respectively. See [confirmed triples](confirmed.csv). NC was used in Phase 3R for observation design. It is a second geographic source, not a previously unseen population or independent author replication.

We use [Phase 3Q masks](../phase3q/study.py), [Kenyan source definitions](../phase3n/README.md) and [NC loader and provenance](../phase3r/METHODS.md). Each field is one area, draw and flag with an eligible start. The three-nearest-neighbour plus spanning-tree graph is rebuilt after masking. Targets are surviving original hull vertices for the rebuild and original hull vertices for the reference. Both start sets are restricted to positive retained points inside both hulls. Before comparing pairs we enforce all individual lower and upper bounds. The study uses simulated deletion and repeated observations. [Region counts](regions.csv) include areas with no eligible starts. In witnesses.csv the two hexadecimal masks use the original area's filtered zero-based ordering. A blank structural_yes means all locally valid vectors are attainable. An entry gives a constructed counterexample, which may differ from the rebuild. The ledger keeps rows with either a structural or realised failure.

## Scale and external graph structure

Each cell is the number of fields out of 100 with at least one possible higher-order conflict. These are structural tests. The simulation did not generate a reconstruction error rate.

| Four-neighbour grid | 10% hidden | 30% hidden | 50% hidden |
|---|---:|---:|---:|
| 6 × 6 | 0 | 1 | 8 |
| 10 × 10 | 4 | 39 | 66 |
| 16 × 16 | 17 | 98 | 100 |
| 24 × 24 | 49 | 100 | 100 |

A larger graph also offers more opportunities to find at least one witness. These field counts do not establish a phase transition or per-site risk. The largest median classification time was about 13 ms on this run. Times exclude network construction and vary by machine.

On the symmetrised [Anaheim](https://github.com/bstabler/TransportationNetworks/tree/d1639b4ef218c17928ba573e806ddf8ba5e7ae6d/Anaheim) and [Sioux Falls](https://github.com/bstabler/TransportationNetworks/tree/d1639b4ef218c17928ba573e806ddf8ba5e7ae6d/SiouxFalls) transportation benchmarks, the corresponding counts were 51 and 2 with one potential target, and 83 and 8 with four. We keep all nodes including centroid connectors and ignore direction, capacity and flow. The two target choices share each simulated field. Targets can be closed or hidden. These are independently sourced topologies with synthetic states, not observed disruptions. Details, including ambiguous-field denominators, are in [scale.csv](scale.csv).

## Reproduction

Use Python 3.12 with [the existing dependencies](../phase3o/requirements.txt), from the repository's python directory. Keep assertions enabled.

```sh
python -m unittest phase4b.test_boundary
python -m phase4b.geography
python -m phase4b.confirm
python -m phase4b.scale
python -m phase4b.universal
git diff --exit-code -- phase4b/regions.csv phase4b/witnesses.csv phase4b/confirmed.csv phase4b/universal.csv
```

The geography, confirm and scale commands also accept a folder argument. This run used verified local copies named n_master, n_ward, nc.shp, nc.dbf, Anaheim and SiouxFalls. Omit the argument for direct downloads. See [Kenya pins](../phase3n/sources.json), [NC pins](../phase3r/transfer.py) and [TNTP pins](scale.py). Raw inputs are excluded. Compare scale.csv without the final timing column. The exhaustive graph-only check and the separate NC flow check were exploratory additions.

**Publication decision.** Integrate the three-shape proof as a candidate theorem for independent review. Retain the established theory behind the fixed-instance equivalence and the rarity of realised higher-order failures as explicit limitations. Do not infer operational health benefits from these tests.
