# Phase 3P | The cost of making one coherent map

**All 208 incompatible fields could be repaired with 313 answer changes. Only five errors disappeared on balance.** Across 66 fields, even the most accurate minimum-edit answer was worse than leaving the inconsistency unresolved. This rules out tie-breaking as the sole explanation.

[Protocol](PROTOCOL.md) · [Proofs](THEORY.md) · [Solver](solve.py) · [Replay](study.py) · [Output](results.txt) · [Affected fields](affected.csv) · [Tests](test_solve.py)

## Same maps, different questions

[Phase 3O](../phase3o/README.md) removed logically impossible individual answers by clipping each prediction to its exact bounds. A single assignment of the missing labels could still fail to explain all answers together. Here we ask how few additional changes suffice to make the entire answer vector feasible. We then compare that vector with the original unmasked graph. Accuracy refers only to this graph reference.

| Measure | Random | Clustered | Total |
|---|---:|---:|---:|
| Nonempty county, draw and schedule fields | 17,616 | 17,435 | 35,051 |
| Eligible queries | 150,161 | 149,374 | 299,535 |
| Ambiguous queries | 49,663 | 16,988 | 66,651 |
| Incompatible fields before joint repair | 177 | 31 | 208 |
| Fields with multiple optimal answer vectors | 56 | 2 | 58 |
| Minimum edits | 271 | 42 | 313 |
| Errors corrected | 145 | 14 | 159 |
| Errors introduced | 126 | 28 | 154 |
| Errors before joint repair | 15,429 | 5,835 | 21,264 |
| Errors after joint repair | 15,410 | 5,849 | 21,259 |
| Fields improved / worsened | 108 / 69 | 14 / 17 | 122 / 86 |
| Incompatible fields after joint repair | 0 | 0 | 0 |

All changes occurred among 2,503 queries in the incompatible fields. Their error count fell from 715 to 710. Under clustered deletion, even choosing the most accurate tied optimum in hindsight leaves 14 additional errors. Across both designs the attainable totals among minimum-edit choices range from 21,167 to 21,337 at the extremes. These are hindsight bounds, not a confidence interval. The frozen rule prefers fewer connected answers, then lexicographically smaller answers in retained input order. It uses no hidden labels. A unique optimal answer vector may have multiple hidden assignments.

### One counterexample in the replay

In Garissa, clustered draw 4 (zero-based), whole-day opening, six of eight eligible starts were ambiguous. The unique minimum repair flipped two correct answers. Errors rose from four to six. This is a constructed masking scenario, with no implication about actual care in Garissa.

### What is identifiable?

A field with m ambiguous answers has at least two observationally indistinguishable extremes when m is positive. For any deterministic rule, some completion forces at least half of those m answers to be wrong, rounded up. A fair coin choosing one complete extreme achieves worst-case expected loss m/2 against a fixed completion. This is a sharp bound for a single field. It is not an estimate of actual errors. The [derivation](THEORY.md) also gives a set-cover reduction for general graphs and explains the exact search.

### Practical interpretation

Keep the definite yes, definite no and unresolved states visible. If a user requires one feasible scenario, show how many answers had to change and whether other equally near answers exist. Do not label minimum correction as recovered truth. The next empirical question is whether independent observation of selected missing vertices reduces ambiguity more efficiently than random observation at the same cost.

## Reproduction

From the repository's python directory, use the [Phase 3O environment](../phase3o/requirements.txt) and the same [pinned inputs](../phase3n/sources.json).

```sh
python -m pip install -r phase3o/requirements.txt
python -m phase3p.study > phase3p/results.txt
python -m unittest phase3p.test_solve
git diff --exit-code -- phase3p/affected.csv phase3p/results.txt
```

The replay used a directory argument containing checksum-verified n_master and n_ward. Without it the loader attempts GitHub downloads. The committed ledger contains one row per affected field, with zero-based draw within county and mask type. The count of fields where every minimum repair hurts is the number of rows with best_errors greater than projected_errors. Best and worst refer to the same optimum edit cost. Other fields require no change.

The solver checks feasibility by constructing a hidden assignment. A separate transitive closure checks each returned witness. Tests compare complete optimum sets against exhaustive hidden assignments for all three-vertex graphs, target sets and observed states with a query, plus 600 seeded graphs of four to ten vertices. Data, eligibility rules and masks come from earlier phases. No new geography or independent validation was introduced. Draws can repeat and share labels. Counts are descriptive. General graph hardness does not prove hardness for these particular county graphs.
