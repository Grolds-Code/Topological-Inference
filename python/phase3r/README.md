# Phase 3R | Which missing observations are worth a visit?

Planning two visits together settled **701 additional connectivity questions** in the clustered Kenya replay. A separate stress test showed that a single reporting error can make an apparently settled answer wrong. Before testing field deployment, prioritise independent verification of critical observations.

[Locked plan](PROTOCOL.md) · [Methods, proofs and replication](METHODS.md) · [Policy code](design.py) · [Tests](test_design.py)

## Looking beyond the next visit

At a budget of five ward inspections per clustered draw, the one-step policy settled 14,787 of 16,988 ambiguous queries (87.04%). Scoring pairs, inspecting the better single member of the best pair and replanning after every visit settled 15,488 (91.17%). The same protocol, seed and ten-permutation baseline reproduced the previous 73 losses to random selection.

- In those 73 draws, the pair policy beat the random mean in 52 and lost in 21. It lost in two additional draws that had previously met or beaten random. Total losses fell to 23.
- Across 2,924 clustered draws with ambiguous questions, pair planning improved on one-step selection in 185, tied in 2,723 and did worse in 16. The other 1,776 draws had no ambiguity.
- The [distinct-pattern check](distinct.csv) counts each county and hidden set once. Across 757 patterns, resolved answers rose from 4,333 to 4,578 of 5,124. Pair planning won on 64 patterns and lost on five. Repeated draws should not be treated as independent evidence.

[Cluster ledger](cluster.csv) · [Replay](study.py) · [Repeat audit](repeats.py)

## A four-hour budget changes the choice

This separate stress test uses the first ten draws of each design per county. Observations are capped by time alone. Each costs 30 minutes plus round-trip travel to the nearest initially retained location. The direct model assumes 30 km/h. Of 6,407 ambiguous questions, 989 started in the most geographically isolated quarter of their county.

| Decision rule | Resolved overall | Resolved at isolated starts | Visits |
|---|---:|---:|---:|
| Highest affordable immediate gain | 4,902 | 772 | 1,587 |
| Gain per minute | 4,935 | 770 | 1,619 |
| Gain per minute with triple weight for isolated starts | 4,920 | 814 | 1,610 |

Compared with ordinary gain per minute, weighting settled 44 more questions at isolated starts and 59 fewer elsewhere. The net cost was 15 answers. Isolation is a geographic proxy. These counts cannot tell us which communities are underserved or which trade-off people would choose.

[County costs](costs.csv) · [Nairobi road comparison](nairobi.csv) · [Travel model](roads.py)

In a separate 200-draw Nairobi replay on 79 connected ward points, 4,634 questions were ambiguous. With the highest affordable gain rule, direct travel settled 4,118, road times settled 3,767 and doubled driving times settled 3,396. Under road times the gain-per-minute rule settled 3,744. Sorting by efficiency does not guarantee the best combination of visits.

## What happens if one flag is wrong?

On 664 first-ten draws with ambiguity, five clean inspections or fewer settled 5,890 of 6,407 questions. Holding the visit sequence fixed, we flipped one randomly selected observed bit per draw. Treating all reports as accurate then declared 5,564 answers settled, of which **270 were wrong** against the unmasked graph. Allowing for any one error certified just **562** answers, all correct by construction under that assumption.

The safety cost is high. The next experiment should compare targeted repeat checks with spending the same minutes on new locations. This simulation provides no estimate of actual reporting error rates.

[Error ledger](errors.csv) · [Certificate derivation](METHODS.md)

## Does the advantage transfer?

A separate check used North Carolina county geometry and two historical birth-count indicators. It tested the original adaptive one-step method at five inspections against ten uniform orders. The outcome, scale and label count differ from the Kenyan study.

| Deletion pattern | Ambiguous | Random mean resolved | Adaptive resolved |
|---|---:|---:|---:|
| Uniform | 2,899 | 647.2 | 2,546 (87.82%) |
| Clustered | 3,059 | 265.5 | 992 (32.43%) |

Adaptive selection beat the random mean in 50 clustered draws, tied in 21 and lost in 29. The aggregate advantage transferred while most clustered questions remained unresolved. This is a test on independently sourced geography. No independent field observations of Kenyan service access were collected.

[Transfer data](transfer.csv) · [Verified input loader](transfer.py)

## Scope

All outcomes are logical reachability statements about the original graph under simulated deletion. Link errors, missing locations, actual travel itineraries and patient outcomes are outside the analysis. The separate experiments do not demonstrate a single policy that achieves all of the gains simultaneously. No new priority or operational effectiveness claim is made.
