# Phase 3N · When a rebuilt network changes the answer

We retained the geographical frame, hid about 30% of ward records and asked whether reconnecting the surviving points could create a path that was impossible even if all missing wards were positive. It could. The outcome depended sharply on the rule used to draw links.

**[Read the manuscript](MANUSCRIPT.md) · [Discuss a field collaboration](PARTNERSHIP.md) · [County-level counts](counts.csv)**

## Evidence at a glance

- Historical registry flags and ward reference points cover 1,388 matched wards across all 47 Kenyan counties. The register's service-name column was empty. We therefore studied opening-schedule flags at ward level. We did not observe service changes, patient journeys or real deletions.
- In 100 random masks per county, 36 counties had a certainly separated case under the primary graph. Of those, 31 had at least one strict reversal. Across the repeated queries, 1,900 of 13,680 certainly separated answers became connected. These numbers measure sensitivity to reconstruction, not the prevalence of erroneous health records.
- The fixed-radius and Delaunay controls had no strict reversals with the original boundary held fixed. The [path argument](MANUSCRIPT.md#4-why-the-graph-rule-matters) explains why under specified conditions. Changing the boundary can itself change the answer.
- An independent implementation of graph construction and component checking reproduced the primary aggregate counts across 9,400 mask runs. It shares data preparation, distance computation and the random seed. This is an internal reproducibility check.
- A different Siaya road-distance indicator showed the mechanism in 158 of 1,000 masks at an 80% cutoff. In Nairobi, network distance changed 15 of 206 constructed connectivity answers compared with straight-line distance. Neither comparison validates a referral or patient route.

## Design and files

| Question | Frozen design | Analysis | Results |
|---|---|---|---|
| How sensitive are ward maps to deletion? | [Primary](PROTOCOL.md) | [study.py](study.py) | [Summary](results.txt), [counts](counts.csv), [Moran tests](moran.csv) |
| Do travel assumptions change connectivity? | [Transport](TRANSPORT.md) | [transport.py](transport.py) | [Road and time scenarios](transport.txt) |
| Does the mechanism recur with another endpoint? | [Transfer](TRANSFER.md) | [transfer.py](transfer.py) | [Siaya](transfer.txt) |
| Can the main result be reconstructed? | Same masks | [replay.py](replay.py), [tests](test_transport.py) | [Replay](replay.txt) |

In counts.csv, filter to schedule=all for pooled totals. The four individual schedule rows sum to that row and should not be added again. The last column counts masks with any reversal across schedules. D means Delaunay. A strict reversal is a new connection from a certainly separated positive start, holding target geography fixed. The rebuilt-rim columns let the target change too. Counts are repeated scenario queries. They are not independent respondents.

## Sources and limitations

[Input manifest](sources.json) contains exact revisions and SHA-256 checks for the historical Ministry of Health facility list via [afya-atlas](https://github.com/MrLoU1s/afya-atlas), [Open Admin Data ward points](https://github.com/open-admin-data/kenya-administrative-divisions), and [Siaya analytical table](https://github.com/jerryonundo/siaya_hospitals_access/blob/ccaecd36e71bbc6fd341c4859a127383c54adecb/Results/Siaya_Final_Analytical_Table.csv). See [Siaya documentation](https://github.com/jerryonundo/siaya_hospitals_access/blob/ccaecd36e71bbc6fd341c4859a127383c54adecb/Data/Documentation/DATA_SOURCES.md) for coverage and source uncertainty. Ward names were normalised, unique matches aggregated and Kiritta omitted for missing latitude. Correct name matching does not validate positions or historical boundaries. Open Admin Data and the registry mirror identify their attribution licences. Consult original terms before reusing data. This directory distributes code and aggregate analysis only.

[Road input](https://github.com/KevKibush/kenya-roads-webmap/blob/682b52a92d15f82e7c4824476d6736494d1224fc/Data/Road_Network.geojson) is a public web-map layer, not an independently verified routing authority. For this run the pinned blob was retrieved in line ranges and 17,925 Nairobi features were selected. The standalone loader reads that revision as a whole and checks its Git blob ID. It uses the same county filter. We tested the extracted geometry, not the direct web download in this runtime. Road vertices rounded to five decimal degrees were joined where identical. Each segment is undirected. Only shared vertices connect roads. Duplicate edges retain the faster assumed speed. Coordinates are locally projected about 1.3° south. A one-kilometre nearest-vertex cutoff and common connected component retain 79 of 81 eligible wards. Two straight access legs at 4 km/h plus model speeds of 30 km/h paved and 15 km/h unpaved give illustrative times. The slower model halves road speeds only. Congestion, gradients, access restrictions and actual trips were not observed. A separate SHA geocoding candidate was rejected at screening because 2,916 rows had only 806 distinct latitude values and geocoding accuracy was not established.

## Reproduction

From python/ with Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0. Commands require internet for pinned inputs by default. The first command regenerates counts.csv and moran.csv.

~~~sh
export OPENBLAS_NUM_THREADS=1
python -m phase3n.study | diff - phase3n/results.txt
python -m phase3n.replay | diff - phase3n/replay.txt
python -m phase3n.transport | diff - phase3n/transport.txt
python -m phase3n.transfer | diff - phase3n/transfer.txt
python -m unittest discover
~~~

For offline runs, pass a directory containing the unchanged files named n_master, n_ward and n_si as the first argument of each module. Pass the complete Road_Network.geojson as the second argument of phase3n.transport. Tests use no network. The CLI stops if a source fails its integrity check. Results may vary under different floating-point or triangulation implementations near tied distances.
