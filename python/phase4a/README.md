# Phase 4A | What does checking the whole map add?

[Manuscript](MANUSCRIPT.md) · [Priority review](REVIEW.md) · [Search log](search.json) · [Plan](PROTOCOL.md) · [Conflict ledger](conflicts.csv)

**A pairwise check detected 204 of the 208 incompatible fields.** Four passed every pair check but failed on three answers together. The exact solver and a separately implemented flow model agreed on all 208 repair costs. The simplest defensible paper centres on the difference between what individual answers, pairs and a full assignment can establish.

| Question | Audit decision |
|---|---|
| Are marginal bounds new? | Treat as elementary background in partial identification and monotone reachability. |
| Is there a useful graph-specific result? | Yes. A forbidden-region test constructs a common assignment or exhibits a conflict. Its priority remains open. |
| Are exact repairs needed everywhere? | Pairwise and full edit counts agreed in 203 affected fields. This does not ensure the same optimal vectors. |
| Did consistency restore accuracy? | Net five fewer errors across 313 edits under the locked tie rule. No uniform accuracy claim. |

## Reproduce

Run from the repository's python directory using Python 3.12 and the [tested dependency versions](../phase3o/requirements.txt).

```sh
python -m pip install -r phase3o/requirements.txt
python -m unittest phase4a.test_audit
OPENBLAS_NUM_THREADS=1 python -m phase4a.audit
git diff --exit-code -- phase4a/conflicts.csv
```

The replay here used a directory argument pointing to verified n_master and n_ward files. Without one it requests the [pinned data](../phase3n/sources.json) via GitHub. Do not disable Python assertions. [Source and attribution notes](../phase3n/README.md) apply.

- [audit.py](audit.py) reconstructs each previously flagged field using Phase 3Q masks and bitset reachability, reruns the Phase 3P solver, checks every original ledger metric and calculates the pairwise distance by maximum bipartite matching. It compares the new [flow formulation](flow.py) to the solver on exactly those fields. This does not retest the absence of conflicts in the other fields.
- [test_audit.py](test_audit.py) tests 300 seeded small graphs against explicit completions and all individually admissible answer vectors for pairwise cost. It checks union closure, witness minimality and an arbitrary-order construction through nine hidden branches. The full local test suite passed 125 tests.
- In conflicts.csv, draw is zero-based within county and design. hidden_bits is the deletion set in hexadecimal, with the least significant bit representing local vertex zero. The yes column gives the required positive start and no lists a minimal conflicting set of required negatives. Vertex numbers index the county after preprocessing. Distances count changed query answers. The four higher-order rows were independently checked by enumerating 4,864 assignments in total.

## Publication decision

Proceed to external methods review. Keep the paper scoped to the fixed-graph results. A web-based scoping review and internal solver replication cannot establish priority or validate patient access. The next external check is a graph theorist's search for an equivalent closure or reachability result, alongside a blinded replication using a separately justified graph. Phase 3S remains paused.
