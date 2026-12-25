# Methods addendum · Incomplete spatial records

## Source and analysis sequence

[IDEAMAPS Models](https://doi.org/10.5281/zenodo.14699939), general healthcare Kisumu GeoJSON at Git commit 4e97ed21064081c33bf255de8f958c4cf91e9e51. Blob 54fbd65668c6c629104391ca9245c8f468c2852b. The [loader](study.py) fixes the raw path and SHA-256. Coordinates use longitude then latitude. Every point is distinct. No service records were obtained from patients, and no source file is redistributed here.

The initial plan followed schema and sample inspection. Only after fixing the plan did we count completeness. The [amendment](AMENDMENT.md) preceded graph evaluation. The [decomposition](DIAGNOSTIC.md) followed observation of the reversals. These are internal design records, not external preregistration. There was no model fitting or selection of an optimal neighbourhood on held-out facilities.

## Graph

Use great-circle distances with mean Earth radius 6,371.0088 km. Form an undirected edge whenever either endpoint selects the other among its k nearest neighbours. Include edges from a minimum spanning tree on the complete distance matrix. For the alternative triangulation and convex hull use local equirectangular coordinates with longitude scaled by the cosine of mean latitude. The boundary comprises hull vertices. Rebuilding changes both potential neighbours and the available boundary. No facility outside the file enters this graph.

## What can be inferred?

For source s with a known YES, let R be the proposition that a path of YES vertices reaches the hull. R is increasing under changing NO to YES. For any partial labelling, replacing unknowns by NO and by YES attains the lower and upper limits of R, respectively. These limits are sharp under unrestricted completions. Correlations among services or a documented structural meaning of N/A could narrow the feasible set.

If the limits differ, a shortest path in the graph without known NO vertices, weighted one per unknown and zero per YES, minimises the number of unknowns that would need favourable confirmation. For the opposite answer, split vertices into input and output with capacity one at unknowns and capacity |V|+1 at YES vertices. Discard NO vertices and connect hull outputs to a sink. A minimum cut counts the fewest unknowns that could certify separation by being NO. Unresolved queries admit such a finite cut, since blocking all unknowns separates the source. These are existential certificates, not worst-case search complexity.

Deleting unknown vertices without adding edges and keeping the original hull restricted to retained sites is equivalent to the lower completion. Reconnecting the remaining vertices removes that equivalence. Geometry can create paths that were impossible even in the upper completion of the original graph.

## Selective disclosure

For each query independently, reset the mask. For path policies, find a least-cost path through vertices not yet known NO. Known YES costs zero. Unknowns cost one check or twice their direct distance to the source. Dijkstra search breaks equal costs by hops and then vertex index, using source-file order. Reveal the first unknown on the chosen path. Recompute after each answer. The nearest comparator reveals the closest unqueried location regardless of path. Every policy stops on a verified all-YES path, when no optimistic path remains, or if the next prescribed check exceeds a cap. In the latter case the result is unresolved. A weighted path minimises the cost of this optimistic candidate, without guaranteeing minimum expected cost over all possible responses.

Reference labels use a separate reverse flood. The tests compare against exhaustive binary completions of every partial assignment on a small graph, including certificate sizes, and audit callback access, budgets and distances. Because service fields and sources recur, the counts are descriptive. The restricted benchmark measures the ability to recover a graph property under masking, not ascertainment of actual service delivery.
