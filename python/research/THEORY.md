# What an observation system can certify

These are elementary derivations and applications of established tools. We make no priority claim. A map is the independent sampling unit. An alarm is a binary decision about the whole map. Confirmation means an audit found a genuine reporting failure. These three levels must stay separate.

## 1. Identified sets and a recovery condition

Suppose latent events have Poisson mean λ≥0 and independent reporting probability p. The generating function of reports is exp(λp(z−1)), so only μ=λp enters the likelihood. For known μ and 0<l≤p≤u≤1 the sharp set for λ is [μ/u, μ/l]. Every point in that interval is attained by choosing p=μ/λ for positive λ. If μ=0 the set is {0} under l>0. Allow p=0 and silence can be compatible with arbitrarily large incidence. These are population statements. Plugging one noisy count into μ does not preserve them.

For independent cells with known means and no cross-cell restrictions the sharp set is the Cartesian product. Any proposed topological property of the latent field is identified exactly when it is constant on that product. Proof: two feasible fields give the same joint law, including after any deterministic or independently randomised transformation. Conversely a constant property is determined by the identified set. For example, a 3×3 grid of report means all equal to 1 allows incidence 2 on the rim, with either 1 or 2 in the centre, when reporting lies in [1/2,1]. Above level 1.5 the first has a loop and the second fills it, using the v0.1 vertex cubical convention.

An independent representative registry of m true events with accurate linkage gives a reporting proportion p-hat. Hoeffding gives |p-hat−p|≤sqrt(log(2/δ)/(2m)) with probability at least 1−δ under iid Bernoulli verification. Intersect the resulting p interval with physical bounds. Combine with a simultaneous interval for μ by dividing opposite endpoints and allocating error by a union bound. If the lower endpoint is zero, withhold a finite upper bound unless stronger information is available. Biased registry inclusion can invalidate recovery.

## 2. A simple obstruction to alarm power

Let D be the event of an alarm. For any affected law P and admissible clean law Q, P(D)≤Q(D)+TV(P,Q), immediately by the supremum definition of total variation. If a detector must satisfy Q(D)≤α for every allowed Q, power is bounded by α plus the distance to the closest allowed null (take an infimum). The same holds for randomised decisions by averaging level sets. If the laws coincide then power cannot exceed size. In particular a clean world with genuinely reduced incidence at both depressions can duplicate the reported law of the two v0.2 worlds. This clean mimic is a theoretical counterexample outside the two simulated null families.

The 73.06 percentage point difference in archived false alarms measures separation for one event in two empirical samples. It is not a population TV estimate. In an unrestricted new null family one could put all mass on an alarm-triggering input. Uniform validity therefore needs assumptions.

## 3. A sufficient finite-sample threshold

Freeze a scalar map score before calibration. For G prespecified clean laws, take n independent maps within each. Let F_g be a score CDF and q_g its left (1−α) quantile. Use strict alarms S>t. Define k as the smallest integer in 1,…,n+1 with

    Pr{Bin(n,1−α) ≥ k} ≤ δ/G.

Choose the maximum across groups of their kth smallest scores. Rank n+1 means +∞. The probability that at least k scores lie strictly below q_g is bounded by the displayed tail since F_g(q_g−)≤1−α. A union bound gives t≥q_g simultaneously with probability ≥1−δ over calibration. Then every group's future alarm probability is ≤α. Every mixture of these same laws inherits the bound by linearity. Cross-group independence is unnecessary. If the new null is within TV radius ε of a covered mixture, the guarantee weakens to α+ε, capped at one.

This controls a fixed map-level score, including internal spatial dependence. It does not cover new nuisance mechanisms, repeated monitoring over time, a score selected on the same data, or a different rule using ≥ at ties. A constant score is a counterexample to replacing > by ≥. A threshold of infinity illustrates why false alarms alone are insufficient.

## 4. A necessary threshold and a power ceiling

For a single stress null Q, draw n fresh scores independently. Choose an integer j with

    Pr{Bin(n,1−α) < j} ≤ δ/2.

Use the jth smallest score L or minus infinity for j=0. Since F_Q(q_Q)≥1−α, the probability of fewer than j scores at or below q_Q is at most δ/2. Thus L≤q_Q with high probability. Any deterministic common cutoff t satisfying Q(S>t)≤α must satisfy t≥q_Q, hence its alarm event is contained in {S>L}. This argument holds simultaneously for every such t.

Independently draw m affected maps, equally many from each of the eight fixed alternatives. Conditional on L, their indicators at L are independent bounded variables. Their average expectation is the equal-stratum alarm probability at L. Hoeffding's one-sided inequality and the preceding inclusion give a simultaneous upper confidence limit for the mean power of every feasible cutoff,

    min(1, observed fraction above L + sqrt(log(2/δ)/(2m))).

The two errors total at most δ. Discreteness is allowed. Affected samples cannot be reused to select the score for this calculation. This restricts a single monotone threshold family on a specified score. A different statistic, a covariate-dependent cutoff, or a different simulator requires a new analysis. Affected-map alarms can occur away from the suppressed area, so this bound does not evaluate audit localisation.

## 5. When adaptivity cannot help

Given the map, take a fixed maximum budget B, binary feedback consisting exclusively of definitive success or failure, and utility equal to at least one success. Assume no other observations arrive and no resource constraint except the same feasible sequences for both policies. Freeze a policy's random seed. Record the sequence it would choose after failures only. A fixed policy executing that sequence has exactly the same probability of no success by the chain rule along the all-failure path. Averaging over seeds proves equal optimal value. Independence of audit outcomes is unnecessary. Stopping at success may save cost.

With K equally likely disjoint candidate regions, exactly one hidden target, independent per-visit sensitivity s and enough distinct cells per region, a fixed allocation b has success 1−sum((1−s)^b_i)/K. The gain of the next visit in region i is s(1−s)^b_i/K. Moving a visit from a region with at least two extra visits to the less visited one cannot hurt. With B=Kq+r, balanced counts q or q+1 are optimal. This is an oracle benchmark conditional on known candidate regions.

Counterexample with richer feedback: four equally likely targets, two actions allowed, each either a perfect single-target inspection or a diagnostic that reveals which pair contains the target but never confirms it. Here diagnosis then one inspection succeeds with probability 1/2, tying two fixed inspections. If the diagnostic instead reveals the exact target, adaptive success becomes 1 versus 1/2 fixed. A noisy signal that names the correct target with probability 0.8 yields 0.8 by following it. Hence record the information provided by unsuccessful visits before asserting an adaptive benefit. False positives, changing costs and objectives rewarding several discoveries also require fresh analysis.
