# Phase 3R | Methods and replication

The [locked plan](PROTOCOL.md) at a055361 follows the [Phase 3Q experiment](../phase3q/README.md). All new decisions are simulated. The graph, known labels, targets and starts are fixed before selection. A settled answer is a retained positive start whose path to an open original boundary vertex has the same truth value for every possible assignment of missing labels. Closing and opening every unknown gives sharp bounds by monotonicity. This is a connected-component query in a binary graph. No inference about persistent higher-dimensional features follows.

## Rolling pairs

For one flag write $`L`$ for reachability through observed positives and $`H`$ for reachability when every hidden vertex is also positive. Define $`S(A)`$ by adding the number of initially unresolved starts newly connected when A opens to the number newly disconnected when A closes. The single-visit expected gain at $`x`$ is $`S(\lbrace x\rbrace)/2`$. For a pair $`x`$,$`y`$ the expected gain is

```math
\mathbb E[\mathrm{gain}]=\frac{S(\lbrace x,y\rbrace)+S(\lbrace x\rbrace)+S(\lbrace y\rbrace)}{4}.
```

A pair of sites can be open together, closed together, or split in either direction. The numerator totals the gains across all four outcomes. Dividing by four gives the mean when they are equally likely.

To see this, both-open and both-closed outcomes give the first term. In the mixed outcomes the lower bound changes only through the open member, and the upper bound only through the closed member. These gains cannot overlap within an outcome because the lower bound is contained in the upper bound. Sum across flags. Fair independent statuses for the two sites within each flag are a scoring assumption. No independence between flags is needed for that sum.

Order candidate vertices by descending expected immediate gain, descending degree, then ascending original index. Enumerate pairs in that order, keeping the first maximiser. Inspect only its first member before replanning. At the final visit use the ordinary one-step rule. This optimises each candidate pair under the model. It does not solve the full five-step adaptive problem. The exact search has quadratically many pairs per decision. Reference floods use cached integer bitsets.

The ten original random permutations per ambiguous draw use the Phase 3Q seed and iteration order, including random deletions before clustered ones. The [ledger](cluster.csv) omits zero-ambiguity draws and stores ten times the random average. The [distinct-mask sensitivity](distinct.csv) was added after the main analysis. Grouping keys are county and exact set of hidden vertices. The repeats column includes the first occurrence. Deterministic policies must agree across repeats, but random comparator draws need not.

## Travel and isolated starts

Charge 30 minutes per stop plus two times the minimum travel time to an initially retained location. The location is treated as a dispatch base in both directions. Visits do not create new bases. A 240-minute cap applies separately per draw without a five-stop limit. Stop when nothing fits or all answers have settled. The national direct model assumes 30 km/h on great-circle distances. Gain ranks feasible candidates without dividing by cost. Ratio divides gain by minutes. Weighted ratio first triples gain for starts in the most isolated $`\lceil n/4\rceil`$ vertices by distance to the nearest other point in the original graph's geographical frame. Larger index breaks isolation ties. This proxy measures spatial separation, with no socioeconomic data. Coefficient three is a design choice.

The road analysis reuses [Phase 3N](../phase3n/transport.py), including its pinned road blob, projected distances and five-decimal road vertex rounding. Of 81 Nairobi ward points, 79 lie within 1 km of a node and belong to the largest represented component under that cutoff. Direct and road policies share those same points. Independent Phase 3Q generator initialisation on this sample gives 100 uniform and 100 clustered masks. Route times use 30 km/h paved, 15 km/h unpaved and 4 km/h for both connecting legs. The slow case doubles only road time. Changing the travel model affects costs only. Median pairwise distances were 8.706 km direct and 11.574 km on the road model. Median times were 26.573 and 51.004 minutes. The road layer was read in GitHub line ranges at the pinned revision. Its 17,925 Nairobi features, 318,654 nodes, 324,791 edges and all four medians match the earlier analysis. Travel speeds and service times are assumptions and exclude congestion and route chaining.

## A sharp certificate under at most one error

Hold each clean five-visit policy transcript fixed, including early stops. Flip one bit uniformly over actually inspected ward and schedule pairs. For each start consider the reported schedule unchanged and every version with one inspected bit reversed. Intersect the lower reachable sets across versions and union the upper reachable sets. An answer is certain yes in the intersection and certain no outside the union. These are exact marginal bounds because every version can be realised with at most one global reporting error by leaving other schedules untouched. Each version permits both extremes on unvisited wards. No simultaneous attainability of all marginal extrema is assumed.

If one error is the true maximum and initial labels are correct, the actual reachable set lies between these bounds. Zero wrong robust answers is consequently a code check. The consequential measurement is how many answers remain certifiable. This test does not simulate earlier bad measurements altering subsequent choices or more than one error. Only initially ambiguous queries enter the counts.

## External geography

The North Carolina data are [sf county polygons and records](https://github.com/r-spatial/sf/tree/99a5e62c35056310cde6a2d17646b728cea406b3/inst/shape), independent of the Kenyan ward inputs. See the [sf documentation](https://cran.r-project.org/web/packages/sf/sf.pdf) for provenance. The fixed loader reads bounding boxes from nc.shp and BIR74 and BIR79 from nc.dbf in matching record order. Each flag indicates a count strictly above 3,000. The threshold is a constructed label, with no clinical interpretation. Geographic coordinates are approximated by bounding-box centres. We use 100 counties as one graph, 30 hidden per draw and two flags per observation. Ten random orders are drawn for every draw, including zero ambiguity. The geographic scale, number of flags and fraction observed differ from the Kenya study. These differences prevent attributing the performance gap to geography alone.

## Commands

Use the [Python dependencies](../phase3o/requirements.txt) from the repository's python directory.

```sh
python -m phase3r.study
python -m phase3r.repeats
python -m phase3r.transfer
python -m phase3r.roads
python -m unittest phase3r.test_design
git diff --exit-code -- phase3r/*.csv
```

Direct downloads require access to the original GitHub sources. This replay used local checksum-verified files. Pass the folder containing n_master and n_ward to study, repeats and roads. Pass a folder containing nc.dbf and nc.shp to transfer. Roads optionally accepts a second argument giving the complete original GeoJSON file. The default full-file road download was not exercised. See the [Kenya manifest](../phase3n/sources.json) and [attribution notes](../phase3n/README.md). Input files are not redistributed. All CSV outputs are descriptive aggregates or draw counts.
