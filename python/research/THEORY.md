# What an observation system can certify

These are elementary derivations and applications of established tools. We make no priority claim. A map is the independent sampling unit. An alarm is a binary decision about the whole map. Confirmation means an audit found a genuine reporting failure. These three levels must stay separate.

## 1. Identified sets and a recovery condition

Let $`\lambda\ge 0`$ be the expected number of true events and $`p`$ the probability that each is reported independently. With Poisson events, the report count $`Y`$ has generating function $`\mathbb E[z^Y]=\exp(\lambda p(z-1))`$. The reports reveal only their mean $`\mu=\lambda p`$. If that mean is known and $`0<\ell\le p\le u\le 1`$, the sharp interval is

```math
\frac{\mu}{u}\le\lambda\le\frac{\mu}{\ell}.
```

Better reporting requires fewer true events to explain the same reports. For example, a mean of five reports and reporting between a quarter and a half imply 10 to 20 expected events. Every positive value in the interval works with $`p=\mu/\lambda`$. If $`\mu=0`$ and $`\ell>0`$, only zero is possible. Allow $`p=0`$ and silence can conceal arbitrarily high incidence. A single count cannot substitute for the population mean.

For independent cells with known means and no cross-cell restrictions the sharp set is the Cartesian product. Any proposed topological property of the latent field is identified exactly when it is constant on that product. Proof: two feasible fields give the same joint law, including after any deterministic or independently randomised transformation. Conversely a constant property is determined by the identified set. For example, a 3×3 grid of report means all equal to 1 allows incidence 2 on the rim, with either 1 or 2 in the centre, when reporting lies in $`[1/2,1]`$. Above level 1.5 the first has a loop and the second fills it, using the v0.1 vertex cubical convention.

Independently verify $`m`$ representative true events with accurate linkage. Let $`\hat p`$ be the fraction reported. For independent Bernoulli checks with common probability $`p`$, Hoeffding's inequality gives the following bound with probability at least $`1-\delta`$, where $`0<\delta<1`$.

```math
\lvert\hat p-p\rvert\le\sqrt{\frac{\log(2/\delta)}{2m}}.
```

The right side is the margin of error. Four times as many checks halve it. Intersect the interval with physical bounds. If $`\mu`$ is also estimated, divide opposite endpoints of simultaneous intervals and add their error budgets by the union bound. Withhold a finite upper bound if the reporting lower limit is zero. Biased registry inclusion can invalidate recovery.

## 2. A simple obstruction to alarm power

Let $`D`$ mean that the detector raises an alarm. For an affected law $`P`$ and any allowed clean law $`Q`$, total variation is the largest probability gap over events. Thus

```math
P(D)\le Q(D)+\operatorname{TV}(P,Q).
```

If every clean alarm rate is at most $`\alpha`$, the power is at most $`\alpha+\inf_Q\operatorname{TV}(P,Q)`$. The same holds for randomised decisions by averaging level sets. Identical observations mean a detector with a 5% false alarm limit can detect at most 5% of affected maps with that same law. Genuine incidence reductions at both depressions can duplicate the report law of the two v0.2 worlds. This clean mimic lies outside the two simulated null families.

The 73.06 percentage point difference in archived false alarms measures separation for one event in two empirical samples. It is not a population TV estimate. In an unrestricted new null family one could put all mass on an alarm-triggering input. Uniform validity therefore needs assumptions.

## 3. A sufficient finite-sample threshold

Freeze the map score $`S`$ before calibration. Draw $`n`$ independent maps from each of $`G`$ prespecified clean laws. Let $`F_g`$ be the score distribution function and $`q_g`$ its left $`(1-\alpha)`$ quantile. Raise an alarm only when $`S>t`$. Here $`\alpha`$ is the maximum clean alarm rate and $`\delta`$ is the allowed chance that calibration fails, both strictly between zero and one. Choose the smallest rank $`k\in\lbrace 1,\ldots,n+1\rbrace`$ satisfying

```math
\Pr\bigl\lbrace \operatorname{Bin}(n,1-\alpha)\ge k\bigr\rbrace\le\frac{\delta}{G}.
```

This binomial tail counts how often at least $`k`$ of $`n`$ independent trials succeed at probability $`1-\alpha`$. Each group gets an equal share of the calibration error budget.

Choose the maximum across groups of their $`k`$th smallest scores. Rank $`n+1`$ means $`+\infty`$. The probability that at least $`k`$ scores lie strictly below $`q_g`$ is bounded by the displayed tail since $`F_g(q_g^-)\le1-\alpha`$. A union bound gives $`t\ge q_g`$ simultaneously with probability $`\ge1-\delta`$ over calibration. Then every group's future alarm probability is $`\le\alpha`$. Every mixture of these same laws inherits the bound by linearity. Cross-group independence is unnecessary. If the new null is within TV radius $`\varepsilon`$ of a covered mixture, the guarantee weakens to $`\alpha+\varepsilon`$, capped at one.

This controls a fixed map-level score, including internal spatial dependence. It does not cover new nuisance mechanisms, repeated monitoring over time, a score selected on the same data, or a different rule using $`\ge`$ at ties. A constant score is a counterexample to replacing $`>`$ by $`\ge`$. A threshold of infinity illustrates why false alarms alone are insufficient.

## 4. A necessary threshold and a power ceiling

For a single stress null $`Q`$, draw $`n`$ fresh scores independently. Choose an integer $`0\le j\le n`$ with

```math
\Pr\bigl\lbrace \operatorname{Bin}(n,1-\alpha)<j\bigr\rbrace\le\frac{\delta}{2}.
```

This time we use the lower tail. The goal is to find a lower bound on the cutoff that any acceptable detector of this form must use.

Use the $`j`$th smallest score $`L`$ or minus infinity for $`j=0`$. Since $`F_Q(q_Q)\ge1-\alpha`$, the probability of fewer than $`j`$ scores at or below $`q_Q`$ is at most $`\delta/2`$. Thus $`L\le q_Q`$ with high probability. Any deterministic common cutoff $`t`$ satisfying $`Q(S>t)\le\alpha`$ must satisfy $`t\ge q_Q`$, hence its alarm event is contained in $`\lbrace S>L\rbrace`$. This argument holds simultaneously for every such $`t`$.

Independently draw $`m`$ affected maps, equally many from each of the eight fixed alternatives. Conditional on $`L`$, their indicators at $`L`$ are independent bounded variables. Their average expectation is the equal-stratum alarm probability at $`L`$. Hoeffding's one-sided inequality and the preceding inclusion give a simultaneous upper confidence limit for the mean power of every feasible cutoff,

```math
\min\left(1,\widehat r_L+\sqrt{\frac{\log(2/\delta)}{2m}}\right).
```

Here $`\widehat r_L`$ is the fraction of affected scores strictly above $`L`$. Add a sampling margin, then cap the result at 100%. Any higher threshold can only remove alarms.

The two errors total at most $`\delta`$. Discreteness is allowed. Affected samples cannot be reused to select the score for this calculation. This restricts a single monotone threshold family on a specified score. A different statistic, a covariate-dependent cutoff, or a different simulator requires a new analysis. Affected-map alarms can occur away from the suppressed area, so this bound does not evaluate audit localisation.

## 5. When adaptivity cannot help

Given the map, take a fixed maximum budget $`B`$, binary feedback consisting exclusively of definitive success or failure, and utility equal to at least one success. Assume no other observations arrive and no resource constraint except the same feasible sequences for both policies. Freeze a policy's random seed. Record the sequence it would choose after failures only. A fixed policy executing that sequence has exactly the same probability of no success by the chain rule along the all-failure path. Averaging over seeds proves equal optimal value. Independence of audit outcomes is unnecessary. Stopping at success may save cost.

Suppose exactly one of $`K`$ equally likely disjoint regions contains the target. Each visit to that region succeeds independently with sensitivity $`s`$. Let $`b_i`$ count visits to region $`i`$, with enough distinct cells available. The success probability and the gain from one more visit to region $`i`$ are

```math
U(b)=1-\frac{1}{K}\sum_{i=1}^K(1-s)^{b_i},\qquad \Delta_i=\frac{s}{K}(1-s)^{b_i}.
```

A region with no visits has failure probability one. Each visit multiplies that probability by $`1-s`$. The next visit helps most in a least visited region. Moving one visit from a region with at least two extra visits to the less visited one cannot hurt. For $`B=Kq+r`$ with $`0\le r<K`$, give $`q+1`$ visits to $`r`$ regions and $`q`$ to the others. This oracle benchmark assumes known candidate regions.

Counterexample with richer feedback: four equally likely targets, two actions allowed, each either a perfect single-target inspection or a diagnostic that reveals which pair contains the target but never confirms it. Here diagnosis then one inspection succeeds with probability 1/2, tying two fixed inspections. If the diagnostic instead reveals the exact target, adaptive success becomes 1 versus 1/2 fixed. A noisy signal that names the correct target with probability 0.8 yields 0.8 by following it. Hence record the information provided by unsuccessful visits before asserting an adaptive benefit. False positives, changing costs and objectives rewarding several discoveries also require fresh analysis.
