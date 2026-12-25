# Phase 3G · Recovering a hidden enclosure

**Can fresh observations discover a barrier that routine data completely conceal?** Yes, in a restricted simulation with large separation between site probabilities. The method failed when all observations shared the bias. It also lost most of its power on larger maps and close to the decision threshold.

[Protocol fixed before simulation](PROTOCOL.md) · [All prespecified runs](results.txt) · [Additional geometry](challenge.txt) · [Mathematical limits](THEORY.md) · [Decision records](records.npz)

## What changed since Phase 3F

The target is one binary topological property. A centre is enclosed when it is low and no four-neighbour low path reaches the boundary. High means the missed-event probability exceeds 0.30. This is a marked connectivity query. It gives neither a complete reconstruction nor a persistent homology estimate.

On the primary maps, routine observations have probability 0.125 at every site. A true rate of 0.50 becomes 0.125 when missed events are sampled at one seventh the rate of other events. A genuine low site has probability 0.125 and equal inclusion. No routine map can distinguish these explanations. Every method receives the same routine sample of 200 per site (16,200 draws on a 9×9 grid).

Phase 3F can only verify a proposal from that map. Here we spend up to 810 of 1,960 extra draws on **finding a new proposal**. Adaptive search starts at the centre, sampling sites reachable through estimated low neighbours. It stops exploring past estimated high sites. Each site gets blocks of five observations up to 50, stopping at absolute log likelihood ratio 4 for 0.50 versus 0.125. This stopping rule is a search heuristic. It carries no nominal confidence guarantee.

The proposal uses estimated labels, defaulting unsampled sites to low. Freeze one path, high centre or separating frontier. Divide 1,150 independent representative draws evenly among its sites. Each required direction must pass the [Phase 3F directional test](../phase3f/README.md). Otherwise abstain. The routine-only proposal gets the full 1,960 for confirmation. All scouts share the same confirmation rule. Simulated common random prefixes couple comparisons without revealing future samples to the policy. Unused scouting draws are discarded.

## Results

The primary simulation contained 4,956 enclosures and 5,044 open maps. Each row uses the same 10,000 maps.

| Proposal | Confirmed enclosures | Confirmed absences | Wrong | Abstained | Mean extra draws |
|---|---:|---:|---:|---:|---:|
| Routine only | 0 | 476 | 0 | 9,524 | 1,960.0 |
| Uniform scout | 577 | 2,383 | 0 | 7,040 | 1,956.4 |
| Smallest absolute likelihood ratio first | 1,583 | 3,704 | 0 | 4,713 | 1,956.1 |
| Adaptive search | 2,887 | 4,736 | 0 | 2,377 | 1,501.5 |

Adaptive recovery was **58.25%** versus **11.64%** for uniform scouting. The paired difference was 46.61 percentage points (normal 95% interval 45.21 to 48.01). On 10,000 fresh maps from the same generator it was 2,874/4,996 versus 604/4,996, a gain of 45.44 points (44.04 to 46.83). Each run separately had zero wrong adaptive calls, with a one-sided exact 95% upper limit of 0.030% per map. Both met the frozen criteria. These bounds concern the specific generator, with no adjustment for multiple secondary comparisons.

The adaptive proposal had the correct binary label on 9,485 primary maps. Only 7,623 led to correct confirmed answers. A correct label can still have the wrong proposed path or an inadequately supported frontier. Recovery counts abstention as a missed opportunity. The nominal guarantee is per map, and cannot promise accuracy conditional on answering.

### Where recovery breaks

| Stress case | Confirmed enclosures | Correct absences | Wrong | Abstained |
|---|---:|---:|---:|---:|
| Rates 0.28 and 0.32 | 0 / 1,032 | 1 | 1 | 1,998 |
| Biased scouting, representative confirmation | 0 / 983 | 107 | 0 | 1,893 |
| Bias in all channels | 0 / 974 | 1,018 | 966 | 16 |
| Larger grid and larger interiors | 60 / 1,013 | 835 | 0 | 1,105 |

The near-threshold case had one error in two answers. The fixed likelihood model is misspecified there. The last case jointly changes grid and interior size, so it cannot isolate a grid-size effect. On 13×13 grids uniform scouting assigns the remainder to the lowest indices, and uncertainty scouting starts with 405 draws spread the same way. The shared-bias scenario violates representative confirmation. A separate data collection process must substantiate representativeness. Agreement alone is insufficient.

### Exploratory geometry check

After seeing primary results we added a [separate challenge](challenge.py). Each noncentral site is independently high with probability 0.46 and the centre is low. Among 715 enclosures on 4,000 maps, adaptive search recovered 575, uncertainty sampling 452, uniform 308, and a Gaussian filter of uniform proportions (reflected boundary, sigma 0.65 cells, threshold 0.30) recovered 33. All had zero wrong decisions. Smoothing can erase isolated sites on this deliberately rough field. This single untuned comparator cannot establish superiority over spatial statistics. All policies use the same connectivity readout, so the comparison measures sampling and estimation choices.

## Reproduction and scope

Run from the repository's python directory using Python 3.12.16 with NumPy 2.3.5 and SciPy 1.17.0. The study and challenge write intermediate binary files. Packing replaces records.npz.

~~~sh
python -m phase3g.study | diff - phase3g/results.txt
python -m phase3g.challenge | diff - phase3g/challenge.txt
python -m phase3g.bounds | diff - phase3g/bounds.txt
python -m phase3g.archive
python -m unittest discover
~~~

Load records.npz with numpy.load and allow_pickle=False. The six locked arrays store truth, then four columns per method in table order (proposal, decision, scout draws, number of confirmation sites). The challenge stores truth and decisions in uniform, Gaussian, uncertainty, adaptive order. Codes are −1 abstain, 0 absent, 1 enclosed. Seeds regenerate raw observations. Tests replay the summaries, initial trials of all scenarios and entire challenge, and check the search on all 512 noiseless 3×3 grids.

These simulations assume accessible site-specific independent samples. They supply no field validation, no evidence of any actual surveillance gap and no proof of priority. The next test should separate unknown rate gaps from changes in geometry, include correlated observations, and measure whether a genuinely independent sampling frame is available.
