# CountyBalance v0.1.0

CountyBalance checks whether a county population import still ties to the official state total. It is an offline tool for planning offices, data journalists and data stewards. The report finds missing or duplicate geography records, reconciles sums for two years, and shows which counties contributed most to the recorded change.

```sh
python -B countybalance.py illinois-county-2024.csv 17 2020 2024 --reference illinois-state-2024.csv
python -B -m unittest -v
```

Use Python 3.10+, a Census county totals `ALLDATA.csv` snapshot, one two-digit state FIPS, a pair of increasing years, and optionally the **same vintage** state totals CSV. The dates are July 1 estimate years, not April 1 census counts or estimates bases. Output is JSON: counts in people, published state figures, county sums and signed residuals, separate state-file agreement, county counts and ordered county changes. The archive establishes an aggregate check, not proof every record is correct: compensating errors may cancel. Use the saved checksums and additional auditing against the source when required.

**Benchmark.** All 102 Illinois counties sum to exactly 12,799,088 in 2020 and 12,710,158 in 2024. A separate Census state export reports both same-vintage numbers independently of the county CSV. The measured difference between July estimates is −88,930; Cook County changed by −84,455. A dropped county and one altered state figure each trigger a distinct mismatch.

Bureau Vintage 2024 original [county CSV](https://www2.census.gov/programs-surveys/popest/datasets/2020-2024/counties/totals/co-est2024-alldata.csv) was 1,769,182 bytes, SHA-256 `abcc8720d669e793bbfdcd440eeec37a78db3b452adbe4ccd1eadf7c72b522b9`. Original [state CSV](https://www2.census.gov/programs-surveys/popest/datasets/2020-2024/state/totals/NST-EST2024-ALLDATA.csv) was 41,378 bytes, SHA-256 `b8b50bd345d8a5f33d5c8a28c95aeaa0a50971356f000d9b48276a65fd9022a7`. Each shipped fixture retains the source header and all Illinois rows byte-for-byte. [Census guidance explains annual revisions and why not to combine vintages](https://www.census.gov/programs-surveys/popest/data/tables.html).

Software created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Census Bureau data retain separate attribution. See LICENSE and NOTICE.
