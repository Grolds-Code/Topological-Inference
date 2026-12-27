# Phase 3F · When can a spatial enclosure be verified?

A biased map can suggest where to check. Its blind spots can also prevent the right question from ever being asked. In the hidden discovery stratum, independent verification withheld judgment on all 2,796 genuine enclosures. When verification inherited the same bias in a separate stress test, it confidently ruled out every one of 2,032 genuine enclosures.

This is a synthetic study of a marked centre on a fixed grid. It does not validate disease surveillance, infer the cause of missingness or estimate a persistence diagram. See the [primary protocol](PROTOCOL.md), [replication plan](REPLICATION.md) and [complete tables](results.txt).

## Primary experiment

Each of 20,000 maps samples one of [five 7 × 7 shapes](../phase3d/study.py) and one of three discovery regimes independently and uniformly. At a site the probability p of a missed event is 0.125 or 0.50. A high site has $`p>0.30`$. A centre is enclosed if it is low and no four-neighbour low path reaches the boundary. A solid high centre counts as absence.

Discovery samples 200 events per site at observed rate $`q=\frac{rp}{1-p+rp}`$. When missed events are less likely to enter the sample, the recorded miss rate can be much lower than the true one. Relative inclusion $`r`$ is 1 everywhere, 0.5 everywhere, or 1/7 on high sites and 1 elsewhere. Verification samples independently at p, with at most 1,960 new draws per policy per map.

| Policy | Correct | Wrong | Abstain | Enclosures confirmed / 8,035 | Absences confirmed / 11,965 |
|---|---:|---:|---:|---:|---:|
| Discovery alone | 14,677 | 5,323 | 0 | 2,893 | 11,784 |
| Uniform simultaneous intervals | 904 | 0 | 19,096 | 0 | 904 |
| Selected sites, Bonferroni | 13,010 | 0 | 6,990 | 2,580 | 10,430 |
| Selected sites, joint claim | 13,308 | 0 | 6,692 | 2,878 | 10,430 |
| Joint claim with 5% contamination allowance | 13,023 | 0 | 6,977 | 2,593 | 10,430 |

The primary gain in correct answers per map over uniform verification was 62.02 percentage points (paired normal 95% interval 61.30 to 62.74). The one-sided exact 95% upper bound for wrong answers per map was 0.015%. Both locked criteria passed. Discovery alone produced more correct answers at a substantial error cost.

Uniform verification uses 40 draws per site, simultaneous two-sided Clopper–Pearson intervals and the Phase 3D corner rule. It is a conservative reference. Switching from Bonferroni to the joint test on identical selected counts added only 1.49 points. The remaining gap combines site selection, allocation and directional testing. The experiment cannot attribute it to allocation alone. Only 35.82% of genuine enclosures were confirmed versus 87.17% of absences.

## Why one frozen claim works

[The algorithm](verify.py) proposes exactly one sufficient set of site statements using discovery only.

1. A high centre rules out enclosure.
2. Otherwise a breadth-first search can exhibit a low path to the edge, ruling out enclosure.
3. If the search exhausts the low component, verify a low centre and every high site on its outer neighbour frontier. Any path from the centre to the edge must cross that frontier, even if unchecked interior sites change.

For k chosen sites take $`\lfloor 1960/k\rfloor`$ fresh draws each. Require every proposed low count to have lower tail $`\leq0.05`$ and every proposed high count to have upper tail $`\leq0.05`$ under $`\operatorname{Bin}(n,0.30)`$. Otherwise abstain. Never reverse a rejected proposal or try another path.

Condition on discovery and the true map. A wrong proposal has at least one false site statement. Acceptance requires that particular statement to pass. Monotonicity of the binomial tails bounds this probability by 0.05 under the conditional sampling model. Averaging preserves the bound. This intersection–union argument requires valid conditional site tests, without requiring independence across sites. It controls wrong decisions per map. Error among answered maps can be much higher.

With up to 5% arbitrary iid mixture contamination at each site, a true low can yield rate at most 0.335 and a true high at least 0.285. The robust version tests proposed highs and lows at these respective boundaries. This does not cover unrestricted selection bias.

**Reusing discovery breaks the argument.** On a 3 × 3 grid with known low centre and four high neighbours at 0.3001, choose the neighbour with the smallest count. At $`n=200`$ the low cutoff is 48. Fresh verification falsely accepts with probability 3.57%. Reusing the minimum of four independent counts raises this to $`1-(1-0.0357093)^4\approx 13.54\%`$. See [calculation](checks.py).

## Where inference fails

A separate diagnostic uses another 200 draws per channel per site (19,600 extra draws per map). It flags any absolute rate difference at least $`\sqrt{\log(98/0.05)/200}`$, by Hoeffding and a union bound under equal rates and independent draws. It never enters a decision. The equal-rate control had 10 warnings in 5,000 maps. Stress scenarios use separate random maps, so comparisons across scenarios are unpaired.

- **Hidden discovery, representative checks.** Warnings fired on 3,983/5,000 maps. All 1,993 true enclosures led to abstention. The verifier can reject a bad path but cannot discover a missing ring.
- **Shared bias.** At $`p=0.50`$ and $`r=1/7`$, $`q=0.125`$, exactly the observed low-site rate. All shapes induce identical observations in both channels. There were zero warnings and 2,032 wrong answers on 5,000 maps. Under the uniform shape prior, two shapes are enclosed and three are not. For any rule using only these observations, $`\Pr(\text{wrong})=0.4\Pr(\text{absent})+0.6\Pr(\text{enclosed})\geq0.4\Pr(\text{answer})`$. A 5% marginal error budget therefore permits at most 12.5% coverage in this model. Even that requires accepting at least 40% conditional error whenever coverage is positive.
- **Near threshold.** At 0.28/0.32 the joint rule answered 443/5,000 maps. Moving each verification rate 5% toward the opposite extreme yielded 212 wrong calls in 502 answers (4.24% per map, 42.23% per answer). The robust rule abstained on all 5,000.

## Verification cost and replication

An [exploratory sweep](followup.txt) suggested a cap of 160 draws per chosen site. We then froze the comparison and used [20,000 fresh maps](replicate.txt) from the same generator. The capped and full rules shared sample prefixes. Both produced 13,456 correct decisions, 6,544 abstentions and zero errors. No decisions differed. Separate one-sided exact 95% upper bounds on losing a correct decision and on a capped error were each 0.015% per map.

Mean verification draws fell from 1,958.55 to 785.70 (59.88%). Including 9,800 discovery draws reduces the saving to 9.97%, excluding the optional diagnostic. These are sample counts, not field costs. New seeds test reproducibility within the same five shapes. Generalisation to other shapes and observation processes remains open.

The next experiment should reserve a representative sample for proposing alternative paths or separators before a separate final check. Compare against the capped rule at equal total cost on previously unseen shapes. Report enclosure recovery, errors among answers and abstention separately. Shared bias requires external evidence on inclusion.

## Reproduce

From the repository's python directory, using Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0 in this run. Study and replicate overwrite their respective archives.

~~~sh
python -m phase3f.checks | diff - phase3f/results.txt
python -m phase3f.study | diff - phase3f/results.txt
python -m phase3f.followup | diff - phase3f/followup.txt
python -m phase3f.replicate | diff - phase3f/replicate.txt
python -m unittest discover
~~~

Archives are row-major signed int8 without headers. The six study files contain shape index, regime index (0 equal, 1 half, 2 hidden), truth, warning, site count, then five decisions in table order **except the joint claim precedes Bonferroni**. Shape order is low, rim, opening, solid, strip. Replicate rows contain truth, capped decision, full decision and site count. Codes are −1 abstain, 0 absent, 1 enclosed. Archives record decisions, not raw counts. Seeds in the scripts regenerate counts.

Methodological background includes [Berger and Hsu on intersection–union tests](https://www.public.asu.edu/~rlberge1/papers/statsci96.pdf), [Fithian et al. on inference after selection](https://arxiv.org/abs/1410.2597) and [spatial excursion sets](https://pmc.ncbi.nlm.nih.gov/articles/PMC6709714/). The contribution tested here is the specific grid verification design and its failure cases. Priority has not been established.
