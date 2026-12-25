# Phase 3J · How much outside evidence does a hidden map need?

One independent site can calibrate an entire map **if every site shares the same unknown shift in log odds** and the underlying rates are known precisely. If shifts vary freely, even perfect information at one site can leave the answer unresolved. A finite-sample experiment shows both outcomes and exposes a shortcut in our earlier synthetic benchmark.

[Mathematical results](THEORY.md) · [Frozen design](PROTOCOL.md) · [Main tables](results.txt) · [Equal-data controls](follow.txt) · [Reduced path checks](path.txt)

## What is measured?

The target is a low centre disconnected from the grid boundary through low sites, with four neighbours and a high threshold strictly above .30. The probability refers to a missed event. We simulate a routine source with different odds of observing a missed event and an external source sampled from the target population. A site with both measurements is called an anchor.

The main runs use 3,000 independent 9×9 [3H maps](../phase3h/README.md) each. Every map has **162,000 existing routine observations** (2,000 per site). The common correction is uniform between zero and log 7. The selected anchor has the observed proportion closest to .25, a prespecified heuristic. A simultaneous uncertainty interval accounts for using the routine sample to choose it. Phase 3I uses only external observations to search for and confirm a certificate. Its results benchmark what can be learned without trusting the routine frame.

### Primary result

| External cap | Correct with one selected anchor | Correct with audit alone | Mean external draws, audit alone |
|---:|---:|---:|---:|
| 200 | 1,114 | 16 | 199.96 |
| 500 | 1,957 | 280 | 490.00 |
| 1,000 | 2,409 | 1,302 | 848.73 |
| 1,960 | 2,641 | 2,828 | 917.48 |

Each row uses the same 3,000 maps. Both methods had zero wrong answers and abstained on the remainder. Calibration consumes its full external cap. At 500, calibration confirmed 968 of 1,482 true enclosures and 989 of 1,518 absences. Its gain in correct answers per map was 55.90 percentage points (paired normal 95% interval 53.96–57.84). The fresh-seed replication gave 1,952 vs 242 correct, a 57.00 point gain (55.09–58.91). Each run had a one-sided exact 95% upper limit of 0.100% for wrong calls per map. Both passed the locked criteria. Neither measures field performance. At the largest cap the audit alone answered more maps using fewer observations.

### The comparison that changed the interpretation

After the main result we [froze an additional test](FOLLOWUP.md) granting both strategies the same routine data. Sorting routine logits into two groups by least squares classified **every one of 2,000 new synthetic maps** correctly without an external audit. This exposed how strongly the generator separates rates. Following that split with independent Phase 3I verification gave 1,780 correct answers with 320.53 mean external draws. Single-site calibration gave 1,286 correct using 500. Neither verified method made a wrong call.

We then generated 1,000 pairs with identical routine counts and opposite true labels. World A has no correction. In B the true odds are seven times the routine odds. The routine-only split called every map enclosed, getting all of A wrong. Verification of that split abstained throughout A and confirmed 961 enclosures in B. Calibration correctly answered 997 in A and 641 in B, including **639 pairs correct in both worlds**. It abstained otherwise. These results concern the absolute threshold. A relative split alone cannot distinguish the worlds. The experiments do not establish that calibration is generally superior.

### Where the assumptions fail

Single selected anchor, 500 external observations, 1,000 maps per stress test.

| Scenario | Correct | Wrong | Abstain |
|---|---:|---:|---:|
| Gradual spatial drift | 283 | 1 | 716 |
| Regional step in reporting | 200 | 18 | 782 |
| All routine rates flattened to .125 | 416 | 454 | 130 |
| Only 200 routine observations per site | 2 | 0 | 998 |
| External sample inherits routine bias | 525 | 177 | 298 |

With the correct upper bound on adjacent drift, one-anchor calibration returned four correct answers on the gradient and abstained everywhere on the step and flattened maps. It made no wrong decisions in these three drift-aware comparisons. The price of relaxing the common-shift assumption was severe loss of information. The published sensitivity arms assume a supplied bound. They cannot infer it from a single site.

### A smaller escape certificate

The [oracle calculation](identification.py) gives the minimum number of perfectly measured sites needed to force a decision when bias is unrestricted and one already knows where to check. On an open path the centre itself is redundant. A low centre escapes, and a high centre already excludes enclosure. An exhaustive check caught this issue in the initial count. We preserved the frozen policies and [tested the change separately](PATH_CHECK.md). At 500 observations it gained 12 correct decisions on 2,000 fresh maps, with no losses. At 1,960 both answered 1,901 correctly and abstained 99 times. Mean draws fell from 905.45 to 882.90. This check is implemented in path_check.py only.

## Implication for a Kenya pilot

The first feasibility question for the [proposed partnership](../phase3i/PILOT_2027.md) is whether a reporting correction transfers across sites. Select sites spanning distinct reporting processes, independently reconstruct eligible events and hold entire sites out of calibration. Compare predicted and measured corrections with uncertainty. Test the routine-only split, verified split and audit-only controls alongside calibration. Examine sparse records and common omissions explicitly. A good fit at one site cannot establish transfer. Where representativeness or a usable drift bound cannot be supported, retain direct audits or report non-identification. No patient records or field data were used here.

## Reproduce

Run from python/ with Python 3.12.16 and the pinned dependencies. Simulation commands regenerate the corresponding compressed archives.

~~~sh
export OPENBLAS_NUM_THREADS=1
python -m phase3j.study | diff - phase3j/results.txt
python -m phase3j.follow | diff - phase3j/follow.txt
python -m phase3j.identification | diff - phase3j/oracle.txt
python -m phase3j.path_check | diff - phase3j/path.txt
python -m unittest discover
~~~

Use numpy.load with allow_pickle=False. Decisions are −1 abstain, 0 absence, 1 enclosure. In records.npz scenarios index maps × budgets × columns. Budgets follow the primary table. Truth precedes triples of decision, external draws and inconsistent-interval flag in results.txt order. The unadjusted and bounded controls use no external draws. The bounded control assumes correction in [0, log 7]. For the audit arm the scout and confirmation use independent streams. Anchor samples share the scout prefix through 50 and then the confirmation stream at that site. Index ties are deterministic. All budget looks are descriptive except the locked 500 comparison.

In follow.npz keys primary, A and B contain truth, routine split, verified split, verification cost and calibration decision. In path.npz records contains truth then original decision and cost followed by reduced decision and cost, first at 500 then 1,960. Seeds regenerate observations. Independent here refers to simulated samples or seeds, without external investigators.
