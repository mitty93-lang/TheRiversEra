# SieveDocket v0.1.0

Review grain-size percentile estimates without extending beyond the sampled sieves. The tool identifies exact observed percentages, brackets interpolated estimates, and reports out-of-range or nonunique plateau cases without inventing one diameter.

Run `python3 -I -B sievedocket.py EXAMPLE.json`. Provide ascending [sieve diameter mm, cumulative percent finer] rows and requested percentiles strictly between 0 and 100. Use decimal strings or integers. A nonmonotone curve is invalid and exits 2 with no JSON. An interpolation is linear in log diameter between adjacent measured percentages. It is an estimate from the supplied curve, not a certified soil designation.

Published data: [USGS Professional Paper 1277, table 12, station 2, August 4 1980](https://pubs.usgs.gov/pp/1277/report.pdf#page=176). The table observes 50% finer at 0.125 mm; D10 is not bracketed by the smallest measured sieve. [USGS Data Series 1046 dictionary](https://pubs.usgs.gov/ds/1046/data/Grain-Size_Data_Dictionary.pdf) defines the percentile convention. Tests include independent log-space evaluation for D90 and 100 geometric-midpoint comparisons.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT; USGS source separately credited.
