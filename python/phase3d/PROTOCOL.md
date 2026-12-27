# Phase 3D | Locked internal experiment

Commit before examining simulation results. This is a mathematical stress test of three linked registries and an imperfect audit sample. It is not external preregistration or a field validation. The estimand is the probability of missing a true event in all three registries, not the incidence rate or an individual diagnosis.

## Design

7 by 7 maps. Three lists give seven visible nonempty capture histories per cell. A shared exclusion gate precedes otherwise independent fair captures. Adjust latent Poisson intensity to hold the visible history means at 40 each in a reference setting. The missed fraction is 1/8 or 1/2. Compare five equally weighted shapes: all low, square rim of Chebyshev radius 2, rim with one opening, solid central square of radius 2, and rim with an interior low centre plus an extra exterior high strip. Target: does the high-missingness set (>0.30) enclose the designated low centre, separating it from the grid boundary under four-neighbour travel through low cells? Fix geometry and cutoff before inspecting outcomes.

Independent synthetic audit draws of true events, conditional on inclusion. The inclusion probability ratio for an event missed by all lists versus a visible event is r. Perfect linkage and classification within the audit. Test $`r\in\lbrace 1,0.5,0.25\rbrace`$, plus an adversarial regime $`r=1/7`$ on high cells and 1 elsewhere. The analyst assumes r in [0.5,1] independently by cell. The last two regimes deliberately violate this bound. Run 2,000 replicates per shape, regime and audit size 50, 200 and 1,000 per cell, seed 331704. These large sizes illustrate information limits. No budget feasibility claim.

## Decisions

Use simultaneous 95% Clopper–Pearson intervals (Bonferroni over 49 cells), inverted over the allowed inclusion ratios. Certify enclosure only when every compatible map has it, certify absence when none does, otherwise abstain. Benchmark against a plug-in ignoring selection, intervals assuming $`r=1`$, known-r intervals and a three-list no-highest-interaction point estimate. Include a sensitivity case widening the interval to [1/7,1]. Report wrong decisions per map, abstention, errors conditional on answering, and simultaneous coverage. Do not hide abstentions in the denominator.

Primary endpoint: unconditional wrong definitive decision rate for the bounded-r rule at 200 draws, equally pooling the first two regimes and all five shapes. Require one-sided 95% binomial upper confidence bound below 5% using iid random shape and regime in a separate 20,000-map primary stream. Also require at least 25% definitive answers (point estimate) to call it useful. Secondary diagnostics include exact observational equivalence, prior sensitivity and counterexamples. No promotion on coverage alone. No subsequent threshold tuning. Keep primary and factorial streams separate.
