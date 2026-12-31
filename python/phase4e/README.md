# Phase 4E | What does a successful stop buy us?

[Plan](PROTOCOL.md) · [Policies](study.py) · [Paired comparison](paired.csv) · [All summaries](summary.csv) · [Compressed ledger](replay.csv.gz) · [Durability check](durability.csv)

**Adaptive inspection met the prespecified criterion for current pair sufficiency in both geographic replays. Most comparisons tied. No Kenyan stop identified every uncertain answer.** A stop means that any proposed answers consistent on singles and pairs can be explained together in at least one remaining world. A feasible explanation can still be false. If there is just one proposal to check, use the [direct feasibility test](../phase4a/MANUSCRIPT.md) without buying inspections.

## What was measured

This is a retrospective simulation on geographically derived graphs. A field is one area, one hidden mask and one binary label. A visit reveals the held-out label at one site. No actual visits or service outcomes were measured.

- **Kenya.** The [pinned sources](../phase3n/sources.json) and [linkage code](../phase3n/study.py) retain 1,388 ward reference points across 47 counties. The historical facility mirror supplies four separate schedule flags. A positive ward flag means at least one linked entry says yes. It cannot establish present availability or a patient's ability to travel.
- **North Carolina.** The [pinned example shapefile](../phase3r/transfer.py) supplies 100 county bounding-box centres. Two separate binary fields threshold BIR74 and BIR79 at more than 3,000 births. They provide a different topology and label distribution. They measure no facility access. This is a transfer stress test on a geographic dataset.
- **Edges and targets.** Reuse the [Phase 3Q masks](../phase3q/study.py) and [graph construction](../phase3m/network.py). Edges symmetrise three nearest neighbours plus a spanning tree. Targets lie on the original convex hull. Queries are retained positive interior sites excluding both original and retained hulls. A yes answer means a path through positive sites to a positive target. These edges do not represent verified roads or referral links.

All four input hashes matched. The replay reproduced all 96 area-by-mask aggregate rows and every structural witness in [Phase 4B](../phase4b/witnesses.csv). An initial archive check treated Isiolo's two all-zero rows as missing. The corrected check compares all five counts including zeroes. No ranking or endpoint changed.

Among 35,051 Kenyan and 400 NC fields before deduplication, 607 and 70 respectively permitted some pair-consistent yet impossible proposal. We used only those initially vulnerable fields, keeping the first occurrence of repeated masks within area and label. This left 575 Kenya fields from 28 counties and 68 NC fields. Just 13 and 4 respectively were first recorded under clustered masking. The analysis is enriched for failures by design. These are structural possibilities, not 643 observed mapping mistakes. Labels and masks reuse sites. Counts below are descriptive paired results, without independent-sample confidence intervals.

## Primary comparison

Stop immediately at pair sufficiency or after five visits. An unsuccessful field consumes five visits. The [internal plan](https://github.com/Grolds-Code/Topological-Inference/commit/7bd3447fdf5209f3a8bf1edc7b723fddd74cec44) required fewer mean visits with no loss of success in either geography. The frozen policy retains the initial ranking but can stop early just like the adaptive policy.

| Policy | Kenya visits | Kenya success | NC visits | NC success |
|---|---:|---:|---:|---:|
| Adaptive pair checks | 1.150 | 575/575 | 1.353 | 65/68 |
| Frozen pair ranking | 1.205 | 570/575 | 1.485 | 61/68 |
| Adaptive ambiguity reduction | 1.661 | 571/575 | 2.794 | 55/68 |
| Degree centrality | 2.569 | 485/575 | 4.132 | 25/68 |
| Random ordering, ten per field | 2.852 | 83.2% | 3.988 | 48.7% |

Kenya used 661 versus 693 visits, saving 32 (4.6%). Adaptation used fewer visits in 18 fields, tied in 554 and used more in three. NC used 92 versus 101, saving nine (8.9%). Five improved and 63 tied. Adaptive ranking gained five and four successes respectively without losing a frozen success. The table counts success on the fifth visit. The random comparison averages 5,750 and 680 runs respectively.

**Trade-off.** For each field compute the fraction of originally ambiguous answers that became forced, then average across fields. Adaptive pair checks settled 22.5% in Kenya and 12.9% in NC. Adaptive ambiguity reduction settled 43.5% and 36.9% respectively with more visits. Neither comparison controls for equal realised spending. Under adaptive pair checks, all ambiguity disappeared in zero Kenya fields and one NC field. Use the primary winner only for the stated stopping objective.

## Method and scale

For a candidate site $`i`$ simulate each possible status $`b\in\lbrace 0,1\rbrace`$ using only information currently available. Let $`S_{ib}`$ indicate pair sufficiency and let $`a_{ib}`$ be the remaining ambiguous count. Write $`a`$ for the current count. Rank descending by

```math
\left(S_{i0}+S_{i1},\quad 2a-a_{i0}-a_{i1},\quad \deg(i),\quad -i\right).
```

The first score counts outcomes that permit stopping. The second counts answers settled across both hypothetical outcomes. Equal weights are a ranking choice. They do not estimate a site's chance of being open. The ambiguity comparator drops the first score. Ties favour higher degree then smaller site ID. The simulator looks up the withheld status only after a site is chosen. Simulated errors change subsequent information.

Instead of searching all adaptive policies, each decision evaluates at most twice the remaining site count in [Phase 4B classifier](../phase4b/boundary.py) calls, plus a stopping check. The classifier uses graph traversals and implication tests. This accommodates NC's 30 hidden sites without enumerating over a billion completions. It provides a greedy ranking with no guarantee of minimum cost. The [Phase 4D optimiser](../phase4d/design.py) addresses that harder question on small instances.

## Unequal travel prices

Replace five visits with 240 minutes. If $`d_i`$ is the great-circle distance in kilometres to the nearest originally retained site, charge

```math
c_i=30+2\frac{60d_i}{40}=30+3d_i\quad\text{minutes}.
```

This assumes 30 minutes on site and a separate round trip at 40 km/h. It excludes roads, routing between visits, shared inspections and traffic. Skip unaffordable visits. Cost-adjusted scores divide each gain by price before breaking ties.

| Ranking | Kenya successes | Mean minutes | NC successes | Mean minutes |
|---|---:|---:|---:|---:|
| Pair | 573/575 | 62.9 | 60/68 | 142.1 |
| Pair per minute | 574/575 | 54.6 | 60/68 | 149.3 |
| Ambiguity per minute | 566/575 | 86.2 | 30/68 | 192.3 |
| Cheapest first | 460/575 | 125.2 | 2/68 | 187.5 |

Price adjustment saved simulated time in Kenya but spent more in NC for the same success count. The Kenyan adjusted ranking also settled a smaller mean fraction of uncertain answers (11.3% versus 22.4%). A cheap stop can leave considerable uncertainty.

## Errors and later updates

In each stress we select the first site on the original graph. Reverse the first returned label, or independently remove one uniformly selected edge at that first site for the rest of a separate run. Keep queries and targets fixed. Re-evaluate each resulting inspection set on the original graph with correct labels. A false pass means the policy reports pair sufficiency while this reference does not. Wrong forced answers count fields with at least one answer declared certain that differs from the complete original graph.

| Stress | Apparent stops | False passes | Fields with wrong forced answers |
|---|---:|---:|---:|
| Kenya, reversed label | 575 | 61 | 167 |
| Kenya, omitted edge | 575 | 8 | 12 |
| NC, reversed label | 66 | 5 | 38 |
| NC, omitted edge | 68 | 2 | 0 |

The two error columns can overlap. A forced answer can be wrong even when pair checks suffice. These deliberate errors are sensitivity scenarios. They give no estimate of real error rates.

**Prespecified next inspection.** At each successful clean adaptive stop, try both outcomes at every remaining site. In 88 of 575 Kenyan and 2 of 65 NC stops, at least one outcome breaks pair sufficiency. An extra observation shrinks the set of explanations, which can expose a new contradiction.

**Exploratory follow-up.** Restricting those next inspections to actual withheld flags still exposed a possible loss in 33 Kenyan and two NC stops. This asks whether any such next site exists. It does not simulate a randomly chosen next visit.

| Clean stops | Certified through all later revelations | One-step failure | Deeper failure found | Unresolved |
|---|---:|---:|---:|---:|
| Kenya | 306 | 88 | 4 | 177 |
| NC | 11 | 2 | 0 | 52 |

**Why the certificate works.** Remove vertices that reach a target with all unknowns closed, and vertices unable to reach one even with all unknowns open. The former already supply a guaranteed route wherever touched. The latter cannot be part of a successful path. Each remaining component therefore depends only on its own hidden labels. The global family factors across components, including after later updates. Any infeasible pattern fails in some factor.

Within a component, known-open queries already connected to each other always agree. At most two such query groups or at most one hidden site imply durable pair sufficiency. For other components with up to six hidden sites, [the checker](durability.py) enumerates open, closed and still hidden roles and tests pair sufficiency on the component's queries. It keeps all other hidden sites closed, which is valid by the factorisation above. A failing factor disproves durability. Larger unchecked factors leave the result unresolved. This is a sufficient certification procedure with explicit abstention. The cut-off is computational. It is not a claim that larger components are unsafe.

## Reproduction and ledger

Python 3.12 with NumPy 2.3.5 and SciPy 1.17.0 in this run. Run from the repository's python directory. Supply a directory containing n_master, n_ward, nc.shp and nc.dbf, or omit the directory argument to download the checksum-pinned inputs. No raw inputs are committed.

~~~sh
python -m unittest -v phase4e.test_study
python -m phase4e.study /path/to/inputs
python -m phase4e.summarize
python -m phase4e.durability /path/to/inputs
~~~

The ledger has 12,860 rows, twenty per distinct field. It uses zero-based vertex IDs in source order and a hexadecimal hidden mask. The path lists inspection order. The omitted neighbour joins the first visited vertex in the original graph. Apparent uses the policy's information. True, initial and settled use clean reference labels for the same visited set. Wrong counts individual wrong forced answers. Lost counts adverse counterfactual next outcomes and is minus one where untested. The follow-up file separates adverse withheld next sites from all possible outcomes. Compare decompressed content across compressor versions. The uncompressed SHA-256 is 34ae9b3c42ced144a2e344446923235930008bb39b3b07f3243aee3af8875023.

[Tests](test_study.py) cover order comparisons, budgets, errors, graph symmetry and the certificate against Phase 4D exact durability on 400 small random cases and four constructed networks. All work is retrospective, using fixed simulated masks, proxy edges and one schedule per visit. No policy is validated for operational health decisions.

