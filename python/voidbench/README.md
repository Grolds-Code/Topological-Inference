# VoidBench v0.1

Can two audits reach a reporting failure when incidence also varies? This Python benchmark measures where a method sends investigators. A hit alone cannot establish why a count was low.

**Result.** The hybrid reached 8,478 of 9,000 affected maps, 115 more than spaced minima. A follow-up using depth-ranked local minima reached 8,518. With imperfect verification, the two lowest raw ratios gave the most confirmed hits among the tested policies. The results provide no clear case for deploying persistence over simpler alternatives.

## Reproduce

From the parent python directory, using Python 3.12.16 and the pinned dependencies in requirements.txt, run

    python -m pip install -r requirements.txt
    python -m unittest discover -v
    python -m voidbench.benchmark
    python -m voidbench.ablation

The benchmark uses four worker processes and regenerates voidbench/trials.csv. The follow-up reads that file. Compare stdout against results.txt and ablation.txt. The archived CSV is compressed with gzip. Its decompressed SHA-256 is
`85a7e048e969969ca12ae1d5f27ce176b58972e6c98f3ab43075f3ab9ecece95`.
The development seed family is 87031 with distinct split, family and replicate indices. Random audit picks reuse the same coordinates across families for a given replicate.

## Design

Each map has 17 × 17 cells. Known exposure varies across the grid. Latent incidence multiplies exposure by a smooth random factor. Three independent Poisson report draws conditional on the landscape are pooled. Reporting inside the footprint ranges from 25% to 75% except in the decoy case (40%). Each policy receives the same reports and exposure and selects two distinct cells. The latest footprint is the target. A positive verification occurs independently per cell with probability 85% inside and 3% outside, shared across policies.

Development used 160 maps from four families (disk, pair, sparse, correlated). Six smoothing and separation combinations competed on spaced-policy reach. The winning Gaussian bandwidth of 1.2 cells and spacing of 5 cells were reused wherever applicable. This favours the spaced baseline in tuning effort. A separate 500 clean maps calibrated the scan alert. Final evaluation used 1,000 new maps per family. Crescent, overlap, moving, edge strip and decoy geometries were absent from tuning. Test results are exploratory, with no preregistration.

## Results

Percent of affected maps with at least one selected cell in the target, and percent with a true hit also verified. All nine affected families receive equal weight.

| Two-audit policy | Reach | Confirmed |
|---|---:|---:|
| Uniform random | 20.57% | 17.47% |
| Lowest raw report/exposure ratios | 88.91% | 84.64% |
| Lowest smoothed ratios | 86.27% | 83.06% |
| Smoothed minima separated by five cells | 92.92% | 82.21% |
| Circular Poisson scan with spacing | 91.33% | 80.94% |
| H0 components | 90.62% | 77.72% |
| H1 holes | 88.87% | 76.88% |
| Hybrid | 94.20% | 81.41% |
| Local depth, exploratory replay | 94.64% | 82.10% |

The hybrid gained 1.28 percentage points over spacing (approximate paired 95% interval 0.90 to 1.65). It lost 0.44 points versus the exploratory local rule (−0.71 to −0.17). Intervals use within-family paired differences and independent map replicates, with no multiplicity correction. They describe simulation variation under this generator. Recheck the post hoc comparison with fresh maps before drawing conclusions.

### Where the policies fail

| Test family | Spaced | H0 | H1 | Hybrid |
|---|---:|---:|---:|---:|
| Single disk | 99.3 | 98.7 | 99.0 | 99.7 |
| Two disks, possible overlap | 99.7 | 99.4 | 99.9 | 99.9 |
| Low exposure | 95.5 | 93.6 | 96.0 | 96.9 |
| Edge strip (gradient in CSV) | 100.0 | 100.0 | 55.0 | 99.9 |
| Strongly correlated background | 74.8 | 66.9 | 87.2 | 82.6 |
| Crescent | 89.5 | 86.0 | 94.2 | 92.9 |
| Offset overlapping disks | 99.8 | 99.3 | 92.6 | 99.6 |
| Moving disk | 77.7 | 73.7 | 76.1 | 76.4 |
| Equal-depth low-incidence decoy | 100.0 | 98.0 | 99.8 | 99.9 |

H1 prioritises enclosed depressions and often misses edge strips. The moving experiment pools periods and cannot track motion. Reaching one disk in a pair counts as success even if the second is missed. The decoy can be covered alongside the target without distinguishing their causes. The separate scan alert fired on 55 of 1,000 clean maps and 359 of 1,000 sparse affected maps. The alert does not gate the two picks. Under forced audits, the hybrid returned at least one false verification on 61 clean maps. Clean controls lack strong background variation, so false alarms under that shift remain unknown.

## Implementation and checks

topology.py reduces cubical boundary matrices over the two-element field. Cells enter at their largest vertex value, faces before cofaces. Zero-length intervals are dropped. H0 ranks minima by lifetime on smoothed ratios, including the essential component. H1 uses negated ratios and selects the final vertex filling each hole. No exterior padding is added. The hybrid takes the global minimum and the highest-ranked distinct H1 candidate. Spaced picks fill missing slots. On 17.84% of affected maps H1 had fewer than two positive bars. Policy names include these fallback rules. Tests cover known rings, saddles, plateaus and independent Euler/connected-component checks at 300 thresholds across 50 random fields.

The scan maximises a one-sided Poisson likelihood ratio over clipped disks of radii 1–3. The post hoc comparator keeps the global minimum and chooses the lowest distinct interior 3 × 3 local minimum, falling back to spacing. This also changes candidate eligibility, so it cannot isolate lifetime ranking alone.

Each CSV row gives family, replicate ID, maximum scan score, H1 bar count and per-policy indicators. Hit means target reached, verified means at least one true positive, and positive includes false positives. No personal data were used. The replay summary is separate from the original eight policies.

## Next decisive test

Freeze a shared candidate set and vary only lifetime versus depth ranking. Test fresh seeds, irregular boundaries, no-failure maps with strong background variation and unknown exposure. Choose a primary target in advance, such as confirmed distinct regions per audit, and allow abstention. Field performance, causal attribution and general superiority remain unestablished.
