# When deleting records creates paths in spatial health networks
### A controlled deletion study of ward-level opening schedules across Kenya

Working manuscript for independent methods review · 26 December 2026 · no peer review or field validation

## Abstract

**Question.** Can dropping spatial observations and rebuilding links produce a connection that was impossible even if every deleted location had the attribute under study?

**Methods.** We linked a historical Kenya facility register to ward reference points. Four opening-schedule indicators defined binary vertex labels. Within each county we withheld approximately 30% of eligible wards 100 times, compared optimistic reachability on the original graph with reachability after rebuilding, and repeated with clustered deletion. We examined sensitivity to the neighbourhood rule, boundary and travel metric.

**Results.** Of 47 county graphs, 36 offered at least one certainly separated query under random masking. In 31, a three-neighbour rebuild reversed at least one such answer. Across repeated masks, 1,900 of 13,680 certainly separated queries reversed with fixed boundary targets. No such reversals occurred with a fixed radius or planar Delaunay triangulation. A second ward indicator from a Siaya mainland road-distance compilation also exhibited reversals. In Nairobi, replacing straight-line with mapped road distance changed 15 of 206 full-data answers.

**Interpretation.** Deletion can change the object being measured. Keeping the geographical frame fixed and propagating unknown labels makes changes in evidence distinguishable from changes in connectivity. These are graph properties under controlled missingness. They do not estimate actual service gaps or patient travel.

## 1. Motivation

The [Kisumu analysis](../phase3m/README.md) observed five definite separations that became connections when incomplete records were dropped and nearby facilities relinked. That was a single selected input. We test the mechanism at a different spatial scale and with a different endpoint. This is a conceptual replication. The national register does not supply the earlier 43 service flags or facility coordinates.

A nearest-neighbour rule fixes the number of nominated neighbours but can span longer distances when sites disappear. A fixed radius keeps the same metric cutoff but can leave isolated sites. The distinctions are familiar in [spatial weights construction](https://geographicdata.science/book_annotated/notebooks/04_spatial_weights.html). We ask when relinking creates reachability beyond the most optimistic completion of the original graph.

## 2. Data and estimand

The [2020 Kenya Master Health Facility List](https://www.openafrica.net/dataset/kenya-master-health-facility-list-2020) was accessed through a [pinned mirror](https://github.com/MrLoU1s/afya-atlas/blob/132e2b76c9a107fd2568fcd06e7b0031087a18b0/data/raw/kmhfl-facilities-2020.csv). We matched 11,761 of 12,394 rows to unique county–ward name pairs in [Open Admin Data](https://github.com/open-admin-data/kenya-administrative-divisions/tree/60f507697da89f5c0580a177f15d21f14b679aac). We lowercased and removed non-alphanumeric characters without fuzzy matching. Ambiguous and unmatched names were excluded. One matched ward lacked latitude. The baseline comprises 1,388 of 1,450 ward points across 47 counties. Reference points are neither surveyed facility locations nor validated travel origins. The historical register and reference geography may differ in date and boundaries.

For each schedule (whole day, public holidays, weekends, late night), a ward is positive if at least one linked facility says Yes. A negative requires all linked entries to be No. No matched facility means no baseline label. No missing ward was interpreted as lacking healthcare. A source is an interior positive ward. The question is whether a path consisting entirely of positive wards reaches any convex-hull vertex. Such a path is a construct. It is not a referral chain, an observed catchment or an accessibility standard.

## 3. Design

The [main plan](PROTOCOL.md), [transport plan](TRANSPORT.md) and [transfer plan](TRANSFER.md) were committed before their respective outcome analyses. These are internal design records. The transfer plan followed inspection of the national results and the aggregate Siaya comparison.

Within each county we form an undirected union of the three nearest neighbours in great-circle distance and a minimum spanning tree. The hull uses a local equirectangular projection. Delete the smaller of $`\lfloor 0.30n\rfloor`$ or $`n-6`$ vertices uniformly without replacement. Apply the same mask to all four flags. Repeat 100 times. Clustered masks instead remove the same number nearest a random seed vertex, including that vertex. Some masks recur. Retain starts interior to both hulls.

Let $`R(G,S,B,v)`$ be reachability from $`v`$ to boundary $`B`$ in graph $`G`$ restricted to positive set $`S`$. With retained positives $`P`$ and deleted set $`D`$, the lower answer uses $`P`$ and the upper answer uses $`P\cup D`$. For a retained start $`v`$ the binary answers satisfy

```math
R(G,P,B,v)\leq R(G,P\cup X,B,v)\leq R(G,P\cup D,B,v),
\qquad X\subseteq D.
```

The middle term is the answer for a particular choice of hidden positives. When the two ends agree, the missing labels cannot change it. These bounds are sharp without extra assumptions on labels. A **strict reversal** occurs when the upper answer on the original graph is zero and reachability in the rebuilt graph is one. The primary rebuilt target set is the surviving original boundary. The sensitivity analysis recomputes the hull. Deleted original boundary vertices remain possible endpoints for the optimistic original completion. This makes the reversal criterion conservative.

Alternative graphs use two and five neighbours plus the tree, planar Delaunay, and an unchanged county radius equal to the median original third-neighbour distance. Global Moran I uses a symmetric binary three-neighbour-plus-tree matrix with 999 within-county permutations of the whole-day flag and an upper-tail test. Bonferroni correction covers the 47 exploratory tests. Spatial autocorrelation and reachability answer different questions.

## 4. Why the graph rule matters

**Path lifting criterion.** If every new edge between retained vertices can be replaced by a path in the original graph whose internal vertices were deleted, a strict reversal to a surviving original boundary vertex is impossible. Replace each edge of a proposed positive path in order. The resulting walk is permitted in the optimistic original completion. Removing repeated vertices yields a path.

Fixed-radius edges survive unchanged between retained points. For planar Delaunay graphs in general position and a common coordinate system, consider a rebuilt edge $`uv`$. Choose a point in the interior of the shared Voronoi face of $`u`$ and $`v`$. The two segments from $`u`$ and $`v`$ to that point stay inside their respective retained Voronoi cells, by convexity. In the original diagram, the only other cells along these segments can belong to deleted points, as no other survivor is closer. Choose the face point generically to avoid original Voronoi vertices. Crossing consecutive cells supplies the required old Delaunay walk. This uses the [Voronoi–Delaunay duality](https://doc.cgal.org/4.3/Triangulation_2/index.html). Degenerate ties, coordinate changes, altered boundary targets and other graph constructions require separate treatment. We do not claim priority for this elementary consequence.

In contrast, k-nearest relinking can add edges without such a lift. With strict distances an old neighbourhood nomination between surviving points persists. A surviving tree edge also persists under Kruskal with the same total ordering, because deletion cannot create a lower-weight bypass. This asymmetry helps explain the lack of lost certain connections in the observed three-neighbour runs. Tied distances require consistent ordering.

## 5. Results

| Random deletion, original targets | Counties with eligible separations | Counties with reversals | Reversals / certain separations |
|---|---:|---:|---:|
| Two neighbours + tree | 45 | 44 | 3,857 / 31,487 |
| Three neighbours + tree | 36 | 31 | 1,900 / 13,680 |
| Five neighbours + tree | 28 | 15 | 371 / 2,622 |
| Delaunay | 33 | 0 | 0 / 3,448 |
| Fixed radius | 44 | 0 | 0 / 73,606 |

The primary analysis generated 150,161 repeated source–schedule–mask queries and 627 of 4,700 county-mask runs contained a strict reversal. The pooled conditional fraction was 13.89%. The median county fraction over the 36 eligible counties was 14.25%. The other eleven counties had no certain separation in the tested queries. This includes Kisumu under the ward definition, so the earlier facility result is not reproduced locally by this endpoint.

The four contributions were 441/1,440 whole-day, 628/4,998 public-holiday, 397/1,158 weekend and 434/6,084 late-night reversals. Under clustered masking the primary graph gave 878/19,399, across 27 of 36 eligible counties. Rebuilding the boundary as well as links increased the random three-neighbour count to 2,623. Even the fixed-radius graph gave 2,425 when the boundary changed. A target change alone can create a new answer.

Seven whole-day Moran tests had unadjusted $`p\le0.05`$. None survived the prespecified family correction. This does not establish absence of clustering. Results across masks, schedules and sites are correlated. The denominators also change across graph rules. We report descriptive counts without treating queries as independent observations or ranking counties.

## 6. Transport and source transfer

**Nairobi.** Among 81 matched ward points, 80 snapped to a road vertex within one kilometre and 79 belonged to the largest represented component. Of 3,081 unordered pairs, median straight-line distance was 8.71 km and median mapped route length with access legs was 11.57 km. Illustrative median times were 26.57 and 51.00 minutes. With a common hull, 15, 12 and 11 of 206 source–schedule answers changed relative to straight-line links under road distance, initial time and slower time respectively. Assumptions, access legs and source limitations are in the [reproduction notes](README.md). These are model outputs, not observed travel times.

**Siaya.** The [external analysis](https://github.com/jerryonundo/siaya_hospitals_access/tree/ccaecd36e71bbc6fd341c4859a127383c54adecb) reports mainland ward population within 5 road km of mapped facilities. The 30 matched wards yield 77.92% overall, population weighted. Whole-day positive wards (24) had a median of 82.01%, versus 93.06% in the six other wards. Neither staffing nor patient access can be inferred from this ecological comparison.

At an analytic cutoff of 80% coverage, the three-neighbour rule yielded 225 reversals among 560 certainly separated repeated queries in 1,000 random masks. At 90% it yielded 156/782. At 50% there were no eligible separations. For at least three mapped facilities, the count was 10/142. The fixed-radius control yielded none under the fixed target. The Siaya compilation can share upstream facility information with the register. Its provenance is separate, not necessarily statistically independent.

## 7. Limits and next test

This study manipulates records rather than observing real omissions. Unknown linkage error, changing administrative units, uneven inventory quality, and ward aggregation limit external validity. A no-reversal graph can also supply very few eligible queries. It is not automatically a better description of movement. The road source has uncertain completeness, directionality and speed data. No temporal trends or programme effect are identified.

A defensible next test would lock the frame and service definitions with a data custodian, document inaccessible locations, and compare inferred changes against independent facility audits and actual journeys. See the [collaboration proposal](PARTNERSHIP.md). No manuscript submission, institutional affiliation, endorsement or clinical deployment is implied.
