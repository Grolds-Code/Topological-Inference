# Phase 3M · What survives missing facility records in Kisumu?

**Removing incomplete rows and reconnecting nearby sites reversed five definite network answers.** The underlying recorded service flags did not change. The new links created by rebuilding the graph explain the reversals in this snapshot. A better first step is to retain the original locations and report which answers are unresolved.

[Original plan](PROTOCOL.md) · [Availability amendment](AMENDMENT.md) · [Aggregate results](results.txt) · [Graph diagnostic](diagnostic.txt) · [Methods note](METHODS.md)

## Evidence and scope

We used the [IDEAMAPS general healthcare input for Kisumu](https://github.com/urbanbigdatacentre/ideamaps-models/blob/4e97ed21064081c33bf255de8f958c4cf91e9e51/models/general-healthcare-access-deprivation/scripts/Kisumu/data-inputs/healthcare_facilities.geojson), pinned to an exact revision. See also the [IDEAMAPS repository](https://github.com/urbanbigdatacentre/ideamaps-models) and the [University of Glasgow collection description](https://researchdata.gla.ac.uk/2395/). The file contains 36 distinct point locations across three subcounties. All have a 24 Hours marker. This selected input cannot establish county coverage, facility operations today, or causes of missing entries. We publish code and aggregates only.

The primary question starts from an interior facility with a recorded YES for one service. Can a chain of adjacent YES records reach a facility on the outer boundary of this point cloud? Neighbours are defined by straight-line proximity. These are constructed links. The boundary is a convex hull. Neither has been validated as a referral route, transport network or administrative border. Connectivity here is a property of records on a graph. It is distinct from the earlier missed-event estimand.

### The original full-data comparison could not run

All 43 candidate service columns had 19 N/A entries in exactly the same rows. No complete field met the original full-graph benchmark criterion. Before evaluating graphs, we froze a separate analysis of all 36 locations and a restricted masking exercise. N/A means unknown for this sensitivity analysis. The file alone cannot tell us whether an entry is unavailable, inapplicable or unrecorded.

| Source subcounty | Rows with N/A across all 43 fields | Rows |
|---|---:|---:|
| Kisumu Central | 12 | 17 |
| Kisumu East | 1 | 9 |
| Kisumu West | 6 | 10 |

## Full network · 36 locations

For each question we computed reachability with all unknowns blocked and with all passable. Agreement fixes the answer for every completion. Disagreement means both answers remain possible. The 153 questions span 40 service fields. They share locations and attributes and should not be treated as independent observations.

| Neighbour rule | Connected for sure | Separated for sure | Unresolved |
|---|---:|---:|---:|
| 3 nearest, primary | 73 | 5 | 75 |
| 2 nearest | 41 | 5 | 107 |
| 5 nearest | 86 | 0 | 67 |
| Delaunay | 77 | 0 | 76 |

Treating N/A as NO would report 80 separations on the primary graph. Only five are forced by the recorded flags. In 23 of the 75 unresolved questions, a single strategically located YES could establish connectivity. Two require at least two and 50 require at least three. No single NO could establish separation. These counts describe the smallest possible certificates given favourable answers, not expected audit yield.

### Why the five answers changed

We compared 105 questions shared with the restricted benchmark. Five were definitely separated in the full graph yet connected after rebuilding. They span four services and two starting facilities. In an [exploratory decomposition](DIAGNOSTIC.md), retaining original links among remaining sites gave zero of the five reversals, regardless of which boundary was used. Recomputing links gave all five under either boundary. This diagnostic explains the result for this graph and does not establish which graph best describes travel.

## Masked benchmark · 17 fully recorded locations

We rebuilt the graph on these 17 points and used the 36 nonconstant fields. Of 105 source-service questions, 56 were connected and 49 separated under the full restricted labels. Each trial hid every flag except the known starting YES, then revealed flags only on request. Correctness was checked by an independent reverse flood on the same snapshot. No original N/A was filled.

| Method | Resolved at 8 checks | Resolved at 8 checks and 20 km | Mean checks with both caps | Mean proxy km with both caps |
|---|---:|---:|---:|---:|
| Nearest unchecked site | 71 | 55 | 4.26 | 15.52 |
| Path with fewest unknowns | 104 | 75 | 3.02 | 12.80 |
| Path with lowest distance cost | 103 | 75 | 3.03 | 12.41 |

Both path rules resolved exactly the same questions under both caps, comprising 33 connected and 42 separated answers. **No advantage in decision yield was established for distance weighting on the primary graph.** It resolved seven more questions with five neighbours and one fewer on the Delaunay graph. All unconfirmed answers were abstentions. Zero wrong definitive answers follows from the certificate logic when revealed flags are exact. It is a correctness check, not a clinical accuracy estimate.

Distance is the sum of independent great-circle return trips from the starting site. We have no road network, ferry routes, actual trips or costs. Do not convert these figures to field savings.

## Simulated temporal sensitivity

No second verified observation date was available in this input. We independently flipped non-source flags, kept the source YES and repeated each query 20 times. These are deliberately artificial shocks.

| Flip probability | Stale answers wrong / 2,100 | Distance policy correct | Wrong | Abstained |
|---|---:|---:|---:|---:|
| 5% | 125 | 1,422 | 0 | 678 |
| 20% | 441 | 1,301 | 0 | 799 |

Rechecking can withhold an answer, while carrying forward the earlier answer always issues one. Compare both errors and abstentions. The experiment supplies no estimate of actual changes over time.

## Reproduce

From python/ with Python 3.12.16 and the repository's pinned NumPy and SciPy versions, run the following. The analysis scripts read the pinned GeoJSON directly from GitHub by default. For offline use, append a local path to that exact file to each module command. The loader checks its SHA-256 before parsing. We used a local copy fetched through GitHub and verified against the source blob.

~~~sh
python -m phase3m.study | diff - phase3m/results.txt
python -m phase3m.diagnostic | diff - phase3m/diagnostic.txt
python -m phase3m.test_network
python -m unittest discover
~~~

The test suite is offline. The separate replay command checks both tables against source data. See [network.py](network.py), [study.py](study.py) and [tests](test_network.py).

**Next field question.** With a local data custodian, determine what N/A means for each service, whether excluded facilities belong in the sampling frame, and which links represent actual movement. Obtain dated, independently reconciled records and test a second area before estimating field value. The [Kenya feasibility concept](../phase3i/PILOT_2027.md) remains a proposal.
