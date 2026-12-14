# TenureLens v0.1.0

TenureLens teaches students and civic-data readers how to turn published American Community Survey counts into a renter-occupied share without hiding sampling uncertainty. It reads a local Census table, calculates the approximate 90% margin of error in percentage points, and shows the original counts, uncertainty, and method for each geography.

```sh
python -B tenurelens.py il-counties-b25003.dat --require-all
python -B tenurelens.py il-counties-b25003.dat --geo-prefix 0500000US17031
python -B -m unittest discover -v
```

Use the Census pipe-delimited B25003 tenure table. [Census variable definitions](https://api.census.gov/data/2023/acs/acs1/groups/B25003.html) identify renter-occupied units as a subset of all occupied housing units. TenureLens applies the [Census statistical testing instructions](https://www2.census.gov/programs-surveys/acs/tech_docs/statistical_testing/2025_Instructions_for_Stat_Testing_ACS.pdf#page=4) for a subset proportion and switches to the prescribed ratio approximation if the square-root term would be negative. Inputs use ACS 90% margins, so the common confidence multiplier cancels in the conversion to standard errors and back. Unavailable or suppressed counts are not converted to zero; missing uncertainty also remains unavailable. Output preserves both unclipped intervals and display bounds limited to 0–100%. It does not compare counties for statistical significance or infer household-level outcomes. `--require-all` exits 1 if any selected record cannot be estimated and still writes the receipt; malformed inputs exit 2.

The included file is a row-filtered copy of the official [2023 ACS 1-year B25003 summary table](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/1YRData/acsdt1y2023-b25003.dat). It contains the 22 Illinois county rows present in that 1-year release, not every Illinois county. The source fields are unchanged. All 22 derive an estimate; Cook County yields 42.194122% with a 90% margin of 0.562361 percentage points. An independent Decimal implementation verifies each raw-row calculation. SOURCE.txt records the original file digest and exact extraction.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT license applies to original code. U.S. Census Bureau credited for public survey data and the published approximation.
