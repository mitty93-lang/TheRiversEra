# PriceBasis v0.1.0

Rebase the historical BLS all-items, unadjusted U.S. CPI-U series for reproducible data reporting. The tool checks month labels and series IDs, reports missing months, and calculates relative levels and true same-month year-over-year changes without treating an absent comparison month as zero.

Python 3.10+: `python -B pricebasis.py bls-2023-2024.csv 2023-12`. Input columns are month,series,index; the supported series ID is CUUR0000SA0. The base month must be present. Output is JSON with the input hash and six-place decimal results. This is a historical index transformation, not an inflation projection or a personal spending estimate.

The fixture is an exact numeric projection of 24 published BLS [2023–24 historical values](https://www.bls.gov/cpi/tables/supplemental-files/historical-cpi-u-202412.pdf#page=2) (download SHA-256 `630fbc592ebde8bbd325370a90d3c55c2334c7ff61717fa666fd6ce88d08dc43`, 31,070 bytes). December 2023 is 306.746 and December 2024 is 315.605. The independent [BLS release table](https://www.bls.gov/news.release/archives/cpi_01152025.pdf#page=10) reports the change as 2.9% at published precision. The two source tables are presentations of the same index, not different estimates. Run `python -B -m unittest -v` to reproduce controls.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. BLS credited for source data. See LICENSE and NOTICE.
