# Phase 4F | What can five imperfect readings establish?

[Proofs and assumptions](THEORY.md) · [Locked plan](PROTOCOL.md) · [Certificates](robust.py) · [Coverage](coverage.csv) · [Paired results](paired.csv) · [Error counts](errors.csv) · [Reading histories](histories.csv.gz)

**Confirmation won the planned comparison when the graph was trusted. Allowing a single network error sharply reduced the number of defensible answers.** This is a retrospective stress test on constructed graphs. A certificate is a statement about a path in the model. It does not certify medical access or actual travel.

## Same budget, different use of information

Reuse all 575 Kenyan and 68 North Carolina fields selected for structural vulnerability in [Phase 4E](../phase4e/README.md). Each field combines an area, a missingness mask and a binary label. Kenya uses historical facility schedule flags and NC uses two thresholded birth counts. Originally retained labels, targets and query sites stay fixed. The underlying outcomes are held out from selection and available to the simulator. Four pinned input hashes and archived field counts are checked during reconstruction.

Each decision ranks a site by the summed number of answers that would become certain if it were open or closed, treating decided readings as accurate for ranking. Break ties by degree, then smaller index. That score gives equal weight to two hypothetical statuses without fitting their probabilities.

- **Breadth** visits fresh sites using each first reading to choose the next. If sites run out it repeats the first site by index.
- **Confirmation** reads a selected site twice and resolves a disagreement with a third reading. Once an error is known to have occurred it uses single readings. Both methods spend exactly five readings, each priced equally. Neither method gets the withheld labels for free.

The evaluator allows one reading anywhere in the transcript to be wrong. It certifies a yes or no only when every compatible world agrees. That individual answer survives every feasible later update under the same total error bound. This differs from the Phase 4E test of local consistency.

## Primary result on the given graph

Run each policy six times per field, once clean and once reversing each of the five positions. Recompute choices from the reported history each time. Within each field take the **minimum fraction of initially uncertain answers certified** across those six runs, then average across fields. A field's denominator always uses the supplied graph before inspections. This is coverage of the originally uncertain queries, not an accuracy rate or the fraction of all sites.

| Geography | Breadth minimum | Confirmation minimum | Breadth clean | Confirmation clean |
|---|---:|---:|---:|---:|
| Kenya | 0.147% | 57.603% | 6.306% | 57.603% |
| North Carolina | 0.000% | 33.267% | 4.929% | 33.267% |

Confirmation improved the minimum in 532 Kenyan fields and 46 NC fields. It tied in 43 and 22 respectively. It certified every initially uncertain answer in all six runs in 57 Kenyan and eight NC fields. The clean confirmation run attains the minimum for a mathematical reason. Five readings guarantee two truthful adaptive inspections under the stated model. [Section 4](THEORY.md#4-why-five-readings-can-reproduce-two-truthful-inspections) gives the proof and a worst-case lower bound.

Across 7,716 in-model histories including the clean runs, no robust declaration contradicted the original complete field. The safety check is expected because the actual field belongs to the permitted family. Coverage measures the price of that protection. The [plan](https://github.com/Grolds-Code/Topological-Inference/commit/9508ee30de4d1125834d532ac3b4651d869c35ab) criterion passed for this benchmark. Shared geography, reused masks, conditional selection and deliberate error positions prevent population inference.

## One error in the network as well

Allow either one deletion or one addition between vertices two edges apart in the original graph, or no edit. This local uncertainty set is a modelling choice. The unrestricted variant permits additions between any two unlinked vertices. No simultaneous deletion and addition is allowed. Both retain the one-reading error allowance.

| Error model | Kenya confirmation | NC confirmation |
|---|---:|---:|
| One reading | 57.603% | 33.267% |
| One reading and one local edge edit | 5.784% | 0.396% |
| One reading and one unrestricted edge edit | 4.644% | 0.000% |

Breadth had zero minimum coverage under both edge models in both regions. These figures certify all permitted graph alternatives jointly with the reading uncertainty. They are not averages over randomly sampled broken edges. The graph is a proximity construction and the one-edge neighbourhood may be too narrow or too broad in an application.

## Error diagnostics

Trusting the first reading at each visited site and ignoring later corrections produced wrong forced answers in 1,209 of 2,875 Kenyan breadth histories and 147 of 340 NC breadth histories with one error. For confirmation paths the corresponding first-reading-only numbers were 567 and 84. These are contrasts on the same selected sites, not independent algorithms optimised for error correction.

**Stress outside the contract.** Reverse both first readings of the confirmation policy. The two readings now agree on a lie. On the supplied graph the one-error certificate produced at least one incorrect answer in 232 of 575 Kenyan fields and 28 of 68 NC fields. These are designed stress cases, not estimated real-world error probabilities. Two copies of one faulty source can defeat the guarantee.

## Exploratory analyses after the primary run

**What if every label were known?** [Ceiling analysis](ceiling.py) gives the solver all true site labels and retains local edge uncertainty. The mean certifiable fraction is 46.87% in Kenya and 78.53% in NC. These are ceilings for status-only information on the same queries with that graph uncertainty. Even full labels settle none of those queries in 139 Kenyan and two NC fields.

In the [field ledger](ceiling.csv), single deletions can overturn 2,117 of 5,215 positive Kenyan answers among the original uncertain queries. Local additions can overturn 877 of 1,161 negatives. In NC the corresponding counts are 56 of 56 positives and 229 of 1,508 negatives. These are pooled counts, whereas the coverage estimates weight fields equally.

**What if the ranking respects edge uncertainty?** [Targeted selection](targeted.py) prioritises the expected gain under equal outcome weights in answers that withstand a local graph edit, breaking ties by the previous gain score, degree and ID. It simulates two truthful decisions, the guaranteed equivalent of five confirmation readings for minimum coverage. It checks that the original two decisions and their counts reproduce the clean ledger. No new geography was held out.

| Geography | Original confirmation | Edge-aware confirmation | Improved / tied / worse |
|---|---:|---:|---:|
| Kenya | 5.784% | 12.797% | 156 / 419 / 0 |
| North Carolina | 0.396% | 2.651% | 10 / 58 / 0 |

[Field comparisons](targeted.csv) show no reversal here. A [separate search](search.py) found a [seven-site counterexample](reversal.txt). Sites 0–3 are hidden, sites 4–6 are open queries, targets are 0–2, and only hidden sites 0 and 1 are open. Edges are 0–1, 0–4, 0–5, 1–6, 2–5, 2–6, 3–6 and 5–6. The original ranking inspects 0 then 1 and certifies two answers. The new ranking inspects 2 then 0 and certifies none. No general dominance follows from this replay.

## Reproduce

Use Python 3.12 with NumPy 2.3.5 and SciPy 1.17.0 as in Phase 4E. Run from the repository's python directory. Supply the [same four pinned inputs](../phase4e/README.md#reproduction-and-ledger) or omit the directory argument to fetch them. No raw source records are committed.

~~~sh
python -m phase4f.study /path/to/inputs
python -m phase4f.summarize
python -m phase4f.ceiling /path/to/inputs
python -m phase4f.targeted /path/to/inputs
python -m phase4f.search
python -m unittest -v phase4f.test_robust phase4f.test_confirmation
~~~

The compressed ledger stores 8,359 histories, thirteen per field. The error column is 0 for clean, 1–5 for the reversed position and double for the two-error stress. Reports use zero-based site IDs with binary responses. The yes and no columns are hexadecimal query masks including prior certainties. Coverage counts use only initially ambiguous queries. The any column permits one unrestricted link edit. Wrong counts compare all declarations with the original complete field. Decompressed SHA-256 is 506d5c59dca6ad455f6c6b3af7fd12588d47388ba8a55ac35029a4ffb83e5622.

The [literal reference](test_robust.py) enumerates every compatible hidden assignment and graph edit in 4,096 four-site examples (all labelled graphs and target sets for fixed roles and four transcripts) and 1,000 seeded examples with three to eight sites. The [confirmation tests](test_confirmation.py) check the independent-bit budget through four bits, all error positions for a two-bit example and the ledger inclusion claim. All are internal checks, not independent external replication. No claim of novelty or operational readiness is made.
