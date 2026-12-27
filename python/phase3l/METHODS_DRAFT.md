# Verifying spatial enclosure from biased routine observations under separate site and event budgets

Working methods manuscript · internal simulation study · not peer reviewed

## Abstract

A region of low reported counts may reflect incomplete observation. We study the narrower question of whether a marked low-omission site is disconnected from the edge of a graph by high-omission sites. Biased routine data propose paths or separators. An independent audit checks a single proposed certificate using sequential evidence. We derive a condition under which a local enclosure certificate remains valid on a larger graph and give a counterexample to classification from block averages. In two 1,000-map simulations on 31×31 grids, searching nested windows increased correct decisions by 3.6 percentage points in each run while accessing about 30% fewer routine site summaries. This benefit disappeared for a distant barrier. Inference depends on representative audit observations, and the results do not establish field effectiveness.

## 1. Estimand and observation model

Let $`G`$ be a finite four-neighbour grid with centre $`c`$ and boundary $`B`$. Site $`i`$ has event probability $`p_i`$. A potential reporting application defines an event as omission of an independently eligible record. This requires a real denominator. A cell with no eligible observations cannot be labelled low on the basis of a zero count.

For fixed threshold $`t=0.30`$, let $`X`$ be the subgraph induced by $`p_i\leq t`$. The target $`Y`$ equals one exactly when $`c`$ belongs to $`X`$ and its connected component misses $`B`$. Equivalently its class in relative $`H_0(X,X\cap B)`$ is nonzero. In ordinary terms, the centre has appeared on the map but is still cut off from the edge. The [threshold interval](../phase3h/THEORY.md) for this marked class is a one-feature topological summary. The present study changes the spatial search window at fixed threshold and resolution.

Routine probabilities $`q_i`$ may differ from $`p_i`$. In the principal simulation $`\operatorname{logit}(q_i)=\operatorname{logit}(p_i)-b_i`$ for a spatial gradient $`b`$. No correction is supplied to the search procedure. Without restrictions, multiple underlying maps can generate identical routine observations, as in the [matched-world experiment](../phase3j/README.md). The distinction between systematic and opportunistic data has parallels in [Fithian et al.](https://arxiv.org/abs/1403.7274). Here the systematic source is assumed available for targeted verification only.

## 2. Locality of sufficient evidence

Consider a window $`W`$ containing $`c`$. Let its rim $`R`$ include every vertex of $`W`$ adjacent to a vertex outside $`W`$, and all vertices of $`B`$ inside $`W`$. A local enclosure certificate consists of $`c`$ being low and a set $`S`$ of high vertices in $`W`$ meeting every path from $`c`$ to $`R`$ within $`W`$.

**Proposition.** A verified local enclosure certificate forces $`Y=1`$ for every completion of the unobserved vertices. A verified high centre forces $`Y=0`$. A path of low sites from a neighbour of $`c`$ to $`R`$ generally does not force $`Y=0`$.

**Proof.** Any path from $`c`$ to $`B`$ either stays in $`W`$ and meets $`R`$ at its endpoint, or reaches $`R`$ before its first step out of $`W`$. In both cases the initial segment meets $`S`$. Consequently no such all-low path exists. A high centre is outside $`X`$ by definition. For the final claim take a strictly interior all-low window. Completing the exterior entirely low permits escape. Completing it with a closed high rim immediately outside the window prevents escape. The observed window is identical. ∎

A path of low vertices after $`c`$ reaching the *actual* boundary does force absence, regardless of the centre state. A proposal from a smaller window can use more sites than a different full-grid proposal. We use minimum vertex cuts within each candidate window, with no claim of global site optimality after early stopping.

## 3. Why averaging can destroy the target

Index a 31×31 grid from zero. Let a high square rim be six steps in Chebyshev distance from (15,15), with all other cells low. Move the high value at (9,15) to (8,14). These two cells fall in the same centred 3×3 block. Every block sum remains unchanged, but a straight low path now travels through (9,15) to the top edge. With the same number of independent Bernoulli observations per cell and fixed high and low probabilities, the moved values merely permute two within-block count distributions. The joint distribution of block totals remains identical. Under equal prior weights any rule using only these totals has wrong-decision probability equal to half its answer probability. [Executable construction](search.py) and [test](test_search.py).

## 4. Search and verification

Search centred windows from small to large. At each window split routine empirical logits by one-dimensional two-means. Use the [minimum-cut construction](../phase3k/THEORY.md) to propose a signed set of site labels. Only a locally sufficient claim within the location cap can stop search early. After translating to global indices, freeze one claim before inspecting external outcomes. There is no retry or scale selection using audit data.

This differs from active graph classification such as [Dasarathy et al.](https://proceedings.mlr.press/v40/Dasarathy15.html) in targeting one marked property. For each direction we use [bounded-mean betting](https://doi.org/10.1093/jrsssb/qkad009). An observation $`Z`$ has conditional mean $`p_i`$ given the preceding search and audit history. For a proposed high use alternatives $`q=0.45`$ and .60. For low use .10 and .20. For each alternative, multiply successive factors

```math
F(q,Z)=Z\frac{q}{t}+(1-Z)\frac{1-q}{1-t}.
```

Here $`t`$ is the threshold. The factor compares how well the observation fits the proposed rate $`q`$ versus the threshold. A factor above one increases the evidence for the proposed rate.

Average the two resulting products and accept that direction on crossing 20. At a false direction the conditional expected factor is at most one. The mixture is therefore a nonnegative supermartingale starting at one. Bounded stopping gives crossing probability at most .05. Conditional on the routine data, any wrong proposal contains at least one false direction. Confirming all its directions requires that direction to cross. Thus $`\Pr(\text{wrong decision per map})\leq 0.05`$ under the model. The argument controls neither errors conditional on answering nor the chance of at least one error over a collection of maps. [Full derivation](../phase3i/THEORY.md).

## 5. Evaluation

The [prospective plan](PROTOCOL.md) specifies a paired comparison against full-grid search. The simulation unit is a map. Access counts record unique routine summaries, assuming cached overlaps. The simulation generates every count for comparisons. No wall-clock speedup or reduction in upstream data collection follows from this metric. Sites visited and external events drawn are counted separately.

The [results](README.md) show that gains were entirely additional confirmed enclosures. The two nested strategies agreed on every principal decision. In the distant-rim stress test an early split could consume the audit budget checking a false local structure. A [fresh-sample safeguard](FOLLOWUP.md) suppressed this behaviour, at the cost of full access on those maps. The safeguard was selected after inspection and is exploratory.

## 6. Limits and independent replication priorities

The generator seeds are independent, but the code, study team and primary shape family are shared. The contrast between sharply separated rates, near-threshold rates and correlated samples needs external scrutiny. A representative audit cannot be presumed simply because a second dataset is available. The [proposed validation design](../phase3h/VALIDATION.md) requires independently traceable eligibility, masked adjudication and geographic holdouts.

Before submission, seek independent implementation of the search and verification rules, a broader systematic review, and evaluation on prespecified irregular graphs with documented access costs. The present model omits travel, temporal dependence, unknown facility coverage and sampling without replacement. No novelty priority, disease inference or deployment recommendation follows from these simulations.
