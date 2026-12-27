# Phase 3E | When is a new audit order worth computing?

[Locked plan](PROTOCOL.md) · [Full output](results.txt) · [Layout costs](layouts.csv) · [All-order example](witness.txt) · [Derivations](THEORY.md)

**Decision.** Keep an optimised priority list with relevance checks as the benchmark for larger maps. The exact adaptive policy beats the best fixed sequence by 15.35% on this catalogue, clearing the locked 10% criterion. But after optimising the sequence for skipping logically irrelevant sites, full reordering saves only 0.84%. The latter comparison was added as an exploratory analysis. Neither result is a field cost estimate.

## What was measured

A known low centre is enclosed when no four-neighbour path of low cells reaches the edge. Each 5×5 layout has eight uncertain cells, with stipulated independent probabilities of being low and known audit costs. A perfect visit reveals whether a cell is passable. Every definitive answer must hold under all untested completions. This is a different objective from finding any single failure. An unsuccessful attempt to find a route can still prove enclosure.

Forty layouts per family, 256 possible truths per layout, 30,720 weighted layout–truth combinations. Each layout contributes equally, with exact enumeration inside each. Spokes share a geometry but vary in costs and probabilities. Mixed layouts choose eight uncertain sites from the noncentral cells and make other sites independently passable with probability .40. Exits layouts have eight uncertain neighbours around the centre and two random open boundary sites. Random layouts with fewer than four relevant variables are rejected. No population inference or independence claim across the geometries.

| Strategy | Mean cost | Reversed priors | Shared latent shift |
|---|---:|---:|---:|
| Cheapest cells first | 13.759 | 13.587 | 13.538 |
| Optimal fixed order, early stopping | 8.487 | 11.160 | 8.326 |
| Same fixed order, skip irrelevant | 7.733 | 9.722 | 7.593 |
| Cheapest feasible route heuristic | 7.680 | 8.191 | 7.539 |
| Pivotal probability per cost | 7.295 | 9.026 | 7.166 |
| Order optimised for skipping | 7.245 | 9.152 | 7.116 |
| Fully adaptive optimum under original priors | 7.184 | 9.081 | 7.054 |

Costs are arbitrary units. The mean clairvoyant certificate cost was 5.828 under the original priors. All perfect-test policies answered correctly on every positive-weight completion. The shift columns keep policy trees frozen. Reversal replaces each pass probability $`p`$ by $`1-p`$. The shared shift mixes $`p+0.12`$ and $`p-0.12`$ with equal probability, retaining marginal rates and inducing positive dependence. Under reversal the route heuristic beats the nominal optimum in aggregate, and the nominal optimum loses to fixed order on 11 layouts. A good ordering under one prior can be expensive under another.

| Family | Saving vs fixed | Saving vs optimised skipping | Strict wins vs optimised skipping |
|---|---:|---:|---:|
| Spokes | 23.50% | 0.00% | 0 of 40 |
| Mixed | 4.22% | 0.035% | 2 of 40 |
| Two exits | 10.53% | 2.62% | 18 of 40 |
| All | 15.35% | 0.84% | 20 of 120 |

Ratios use sums of expected costs. About 95.3% of the cost difference between the fixed and adaptive optima is recovered by optimising a skippable priority list. Skipping itself uses observed answers. This is not a claim that feedback lacks value. The strong comparator limits which part of feedback requires changing the order.

## Why order can matter

The largest observed absolute gain over optimised skipping occurred in [exits 24](witness.txt), selected after evaluation. The relevant escape condition reduces to (0 AND (1 OR 3)) OR (2 AND (1 OR 4)), where numbers denote passability. Query 0 first. If blocked, query 2 to see whether any exit remains. If passable, query 1 because it can immediately complete a route. We separately enumerated all 40,320 priority orders using direct completion checks. The best cost was 8.7253 versus 7.8489 for full adaptation. The example demonstrates possibility, not typical performance.

## When visits can be wrong

Each audit now draws events sequentially, paying site cost per draw. Under a representative frame, true passable sites have missed-event probability .125, blocked sites .50. Stop a site on a likelihood-ratio boundary or after 200 draws. An inconclusive visit ends the map undecided. The original perfect-test policies remain frozen. They are not optimal noisy planners.

| Policy | Mean weighted draws | Answered | Unconditional wrong |
|---|---:|---:|---:|
| Adaptive | 429.51 | 98.26% | below 0.0001% |
| Optimised skipping | 433.13 | 98.25% | below 0.0001% |
| Fixed | 505.98 | 98.01% | below 0.0001% |

Under the Phase 3D failure mechanism, a blocked site has relative inclusion 1/7 for missed events. Its observed rate becomes .125. Adaptive decisions then answer 99.24% and are wrong on **31.35% of all maps**. Perfectly executing a decision tree cannot compensate for invalid evidence. The small nominal errors come from exact recursion with rates well separated from .30. They are not guarantees of rare mistakes near the boundary.

## Reproduce

From python/ with pinned requirements, run

    python -m unittest discover -v
    python -m phase3e.study
    python -m phase3e.witness

The study overwrites layouts.csv. Compare stdout to results.txt and witness.txt. Each row gives family, zero-based layout ID, policy, perfect-test expected cost, prior-specific certificate lower bound, two shifted costs, then weighted draw cost, answer probability and unconditional error for nominal and biased sequential audits. The generator in engine.py recovers each layout from its family and ID using seed 331705. Exact refers to finite-state enumeration in floating-point arithmetic. No private data. No claim that the small-grid solver scales to national maps.
