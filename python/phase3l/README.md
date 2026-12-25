# Phase 3L · Can a smaller window verify a larger map?

An enclosure inside a small window blocks escape to the outer edge of a larger map. An open path to the edge of the small window may still meet a barrier outside it. We use this asymmetry to stop reading routine summaries early, while keeping verification on the original grid.

[Working methods manuscript](METHODS_DRAFT.md) · [Internal protocol](PROTOCOL.md) · [Complete results](results.txt) · [Exploratory follow-up](follow.txt)

## Design

Use Phase 3K's 31×31 synthetic fields and gradient in reporting odds, 2,000 routine observations per site, at most 24 independent audit sites and 750 audit events per map. Each policy sees the same map and potential audit observations. From the estimated high and low labels, propose one set of sites sufficient to verify enclosure or absence. Check every direction independently of the selection data. Abstain if that fails.

Full search starts at 31×31. Nested search tries 9×9, 17×17, then 31×31. The intermediate control skips 9×9. All retain the original cells. A local high centre or local enclosure fitting the cap may go straight to confirmation. A low escape claim must reach the actual map boundary. The audit never retries at another scale after seeing verification outcomes.

## Findings

| Run and policy | Enclosures confirmed | Absences confirmed | Wrong | Abstain | Mean summaries | Mean visits | Mean audit events |
|---|---:|---:|---:|---:|---:|---:|---:|
| Primary full | 335 / 496 | 257 / 504 | 0 | 408 | 961 | 15.65 | 573.5 |
| Primary nested | 371 / 496 | 257 / 504 | 0 | 372 | 669.3 | 16.05 | 566.0 |
| Replication full | 331 / 527 | 234 / 473 | 0 | 435 | 961 | 15.20 | 561.6 |
| Replication nested | 367 / 527 | 234 / 473 | 0 | 399 | 665.9 | 15.66 | 552.7 |

Both runs met the prespecified criteria. In each, 36 abstentions became correct enclosures with no losses. The paired gain was 3.60 percentage points (normal 95% interval 2.44–4.76). With zero observed wrong calls the exact one-sided 95% upper bound was 0.299% per map separately in each run. The runs share a synthetic generator.

Starting at 17×17 produced the same individual decisions in both runs, reading 689.5 and 684.8 summaries on average. Starting at 9×9 saved only about 20 more summaries per map. **Routine access fell by about 30% compared with full search, while external visits increased slightly.** Overlaps count once, as if cached. This measures distinct sites requested, not field costs, elapsed time or records originally collected.

## How the strategy fails

- On 300 maps with independently varying site bias, nested search confirmed 20/146 enclosures versus 4/146 for full search. Both confirmed just 24 absences.
- When the audit inherited the bias, neither strategy confirmed any of 161 genuine enclosures. Representative-sampling guarantees do not apply.
- With 14 permitted sites all methods abstained on all 300 maps. Smaller windows cannot remove the need to establish a sufficient fine-grid claim.
- A square barrier at radius six fell outside the smallest window. Nested search correctly answered only 10/300 maps versus 19/300 for full search. There were no confirmed enclosures. It is possible to force two clusters even when all sites in a local window are genuinely low.

After seeing that failure we [froze a guard](FOLLOWUP.md). Require at least one proposed high site in an early certificate to have routine proportion above .30. On 500 fresh remote maps, all 385 unguarded early claims contained a false site statement. The guard expanded to the full map every time, restoring the full rule's 30 correct calls instead of 13. The remaining 470 were abstentions. On 500 fresh standard maps, guarded and unguarded search both made 304 correct calls versus 292 for full search. This guard can reject real but heavily underreported barriers.

## Why pooled averages are risky

The separate coarse diagnostic averages blocks centred every third cell (two cells at each outer edge of the 31-cell axis, three elsewhere). Its unverified split made 509 and 536 errors per 1,000 against the fine-grid label. This is not a matched verification comparison. The [exact construction](METHODS_DRAFT.md) swaps two cells in a single block, preserving the distribution of block totals while opening a path through a ring.

## Reproduce

From python/ with Python 3.12.16 and the pinned dependencies. Both scripts regenerate their compressed archives.

~~~sh
export OPENBLAS_NUM_THREADS=1
python -m phase3l.study | diff - phase3l/results.txt
python -m phase3l.follow | diff - phase3l/follow.txt
python -m unittest discover
~~~

Read the archives with numpy.load and allow_pickle=False. In records.npz each row stores truth, coarse proposal, then seven fields per policy (full, nested, intermediate): decision, final side, visits, events, feasibility, proposed label and certificate size. In follow.npz rows store truth followed by decision, final side, visits, events and invalid-early flag for full, nested and guarded. Decision codes are −1 abstain, 0 absence and 1 enclosure. Tests check full-map completions, early access, paired full-window equivalence, equal block totals and archive replay. The earlier split function assumes 2,000 routine observations per site. Recalibrate it before changing that denominator.
