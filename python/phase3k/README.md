# Phase 3K · Where should independent audits go?

**A location limit can make verification impossible even with plenty of records.** On 9×9 synthetic maps with a 14-site cap, removing redundant boundary checks raised recovery by about seven percentage points. Simple pruning tied the exact optimiser on fresh maps. In a separate 31×31 study, even a planner given the true labels could fit none of 500 certificates into 14 sites.

[Locked study](PROTOCOL.md) · [Main results](results.txt) · [Follow-up design](FOLLOWUP.md) · [Follow-up results](follow.txt) · [Theory and assumptions](THEORY.md)

## What the planner does

A site is high if its true missed-event probability exceeds 0.30. A marked centre is enclosed if it is low and has no four-neighbour low path to the boundary. This is one graph property. A spatial pattern of missed reports cannot establish disease incidence.

1. Split the log odds of the routine rates into two groups by least squares. This generates a candidate map without assuming a known correction. Every site has 2,000 simulated routine observations, or 162,000 per 9×9 map. Routine samples do not count toward the independent audit budget.
2. Choose the smallest set of sites whose **proposed** labels would establish the answer. This can be a high centre, an escape path excluding the centre, or a low centre plus a minimum high separator computed by maximum flow. If this set is too large, abstain before spending.
3. Test the required directions with fresh representative observations, using at most 750 events and the specified site cap. The adaptive variant may revise a contradicted label and start a new check. It charges all earlier visits and records. [Error argument](THEORY.md).

The routine source has unknown spatial bias. The main runs use an increasing or decreasing log-odds correction across one axis, from 0 to 1.6. This changes observed rates without supplying the correction to the planner. The study addresses biased proposals under representative confirmation. A second source with the same blind spots remains a failure case.

## Main comparison

The first 2,000 maps included 1,027 true enclosures. All methods shared proposed labels and potential external observations. The frozen comparison changes only which sites must pass.

| Rule, 14-site cap | Eligible proposals | Confirmed enclosures | Correct absences | Wrong | Abstained | Mean sites visited | Mean events |
|---|---:|---:|---:|---:|---:|---:|---:|
| Whole frontier | 1,472 | 506 | 891 | 0 | 603 | 5.54 | 210.10 |
| Minimum certificate | 1,555 | 579 | 891 | 0 | 530 | 6.06 | 228.48 |
| Adaptive replanning | 1,555 | 569 | 905 | 0 | 526 | 6.16 | 286.16 |

Minimum recovery rose from 49.27% to 56.38%, a paired gain of 7.11 percentage points (normal 95% interval 5.54–8.68). On 2,000 fresh maps from the same generator, it rose from 479/977 to 546/977, a gain of 6.86 points (5.27–8.44). Each run separately had an exact one-sided 95% upper limit of 0.150% wrong decisions per map. Both passed the prespecified criteria. Zero observed errors is specific to these simulations.

Cost means include zero-cost abstentions. Minimum spent more on average because more claims fit. Random and farthest-first masks allowed only one and two complete proposals respectively on the primary maps. Neither confirmed a decision. These controls ask whether predetermined locations contain a full certificate under the proposed labels. They cannot evaluate the value of a survey for other questions. The unverified routine split made 80 errors in the primary run.

### Does the exact optimiser matter?

On 2,000 additional maps an ascending-index greedy deletion rule and maximum flow returned the same decisions, site counts and event costs. Both confirmed 537/949 enclosures versus 478 for the full boundary. There is no demonstrated incremental performance gain over pruning on this family. An [exploratory counterexample](THEORY.md) needs 17 sites after pruning and 16 under the exact planner. The exact method provides a minimum-size guarantee on a fixed proposal.

### Which cap matters?

| Grid and sample | Site cap | Event ceiling | Minimum rule, confirmed enclosures |
|---|---:|---:|---:|
| 9×9 primary | 8 | 750 | 0 / 1,027 |
| 9×9 primary | 14 | 750 | 579 / 1,027 |
| 9×9 primary | 20 | 750 | 969 / 1,027 |
| 13×13 stress | 14 | 750 | 0 / 247 |
| 31×31 follow-up | 14 | 750 | 0 / 248 |
| 31×31 follow-up | 24 | 750 | 165 / 248 |
| 31×31 follow-up | 40 | 750 | 194 / 248 |

The 31×31 follow-up used new maps. At 14 sites, the planner given the true map found no feasible certificate. On an odd 31×31 square even the shortest centre-to-edge escape needs 15 noncentral sites. At 40 sites every true certificate fit, yet verification with oracle labels confirmed only 219 enclosures and 134 absences. Event cost and sampling noise still matter. The larger maps also differ in geometry. These caps cannot be converted to field recommendations. The 31×31 run assumes 1,922,000 existing routine observations per map.

### Identical routine data and different realities

Each pair shares a routine map suggesting a closed square rim. In one world the rim is intact. In the other a randomly selected noncorner site is actually low. Independent audit samples differ between worlds. On 500 pairs the minimum rule correctly confirmed 491 intact rims and zero openings. Replanning confirmed 384 intact rims and 336 openings. It resolved both members correctly in 257 pairs. All other adaptive calls were abstentions. The procedure can recover from a wrong proposal but sometimes discards a good one.

With independent variation in bias across sites, replanning raised correct decisions from 220 to 297 per 500 maps. Under a central step in bias it delivered 160 versus 162. When the audit inherited the gradient, minimum made two errors and adaptive made eleven in 500 maps. Neither confirmed a single true enclosure. See [all stress results](results.txt). Only the primary endpoints were used for the prespecified success decision.

## Before a real pilot

For the [proposed Kenya feasibility study](../phase3i/PILOT_2027.md), start by mapping the eligible reporting locations and the provenance of the independent roster. Decide how physical sites correspond to graph vertices. A cell may contain several facilities or none. Treat unavailable sites as unavailable, retaining uncertainty about their labels. For each proposed decision, calculate the minimum certificate size using only accessible sites. Report the fraction possible across realistic visit caps before recruiting auditors. Budget travel and records separately. Include pruning as a comparator and deliberately sample settings where reporting sources may disagree. Independently adjudicate a held-out set, including cases on which the method abstains. A biased routine map can make a true certificate seem infeasible. Do not use simulated results to classify facilities or direct care.

## Reproduction

Run from python/ with Python 3.12.16 and the pinned NumPy and SciPy dependencies. The first two commands regenerate the respective archives.

~~~sh
export OPENBLAS_NUM_THREADS=1
python -m phase3k.study | diff - phase3k/results.txt
python -m phase3k.follow | diff - phase3k/follow.txt
python -m phase3k.replay | diff - phase3k/replay.txt
python -m unittest discover
~~~

Use numpy.load with allow_pickle=False. In records.npz the key names combine scenario and location cap. Each row starts with truth, routine label, frontier size and minimum size. For each of frontier, minimum, adaptive, random and spread, five columns give decision, distinct visits, events, initial feasibility and attempts. Pair rows alternate closed and opened. In follow.npz each row starts with truth and then groups of size, decision, visits, events and feasibility in [table order](follow.txt). Decisions use −1 abstain, 0 absence and 1 enclosure.

The [scalar replay](replay.py) shares the data generator and planner but replaces the vectorised test with event-by-event wealth updates and distinct site cursors. It checks the first 50 simulations in each scenario (550 rows across budgets and pairs). [Tests](test_study.py) also check restricted access against exhaustive label completions, site caps, evidence thresholds and fresh observations after a contradiction. The first larger-grid run exposed the prior split function's fixed 9×9 reshape. Generalising the reshape reproduced the original 9×9 tables unchanged.
