# Higher-order consistency | internal test plan, 29 December 2026

Exploratory theory. The conjectures and constructions were developed before this commit. Freeze the following checks before executing the Phase 4C enumeration. This is neither external registration nor a blinded replication.

Use the Phase 4B undirected model. Measure the least positive check order for (i) full answer vectors and (ii) all partial answer patterns. A check on a subset may choose a fresh completion. Conjecture that a connected region with k distinct hidden gateways each touching its own private independent leaf characterises graphs admitting failure at order k for k at least two. Test whether partial and full orders separate when intermediate queries encode unions.

1. Compare graph recognition with explicit open-world enumeration for every unlabelled graph through seven vertices at orders two and three. Use the Phase 4B orbit generator, component merging and inheritance by vertex deletion. Count graphs, not labellings. Check the previous pair totals. Higher orders through seven are ruled out by the vertex bound.
2. Compare both fixed-instance orders with literal projections for every graph representative through four vertices, all vertex roles and target subsets. Add 1,000 seeded graphs of orders five to ten (seed 42029) and structured cases including redundant queries and hidden targets.
3. Require zero mismatches, validate positive witnesses and include examples beyond the exhaustive limit. Report any failed criterion and explain any changes. These checks do not estimate field prevalence or demonstrate operational benefit.
