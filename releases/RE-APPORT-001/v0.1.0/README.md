# SeatLedger v0.1.0

SeatLedger shows how the geometric-mean method, also called equal proportions, assigns a fixed number of seats across groups with given populations. It can reproduce the 2020 Census result offline, expose each added seat as a trace, and check a benchmark table for mismatches.

This is a neutral civic-math and numerical-algorithm worksheet. It does not draw districts, predict elections or produce legally binding allocations. It uses the historical apportionment population rather than general resident counts when replaying the Census release.

## Run

Python 3.10+; no dependencies or network. CSV requires `unit,population`; optionally append `expected_seats`. Set `--seats` explicitly and add `--trace` to include every priority award. An optional benchmark with mismatches exits with code 3 and returns the mismatch report.

```sh
python seatledger.py census2020.csv --seats 435
python -m unittest -v
python package.py /tmp/SeatLedger.zip
```

Give each unit one seat. Rank the next seat n using population divided by √(n(n−1)), then add a seat and reconsider that unit's next priority. Ranking compares exact squared rational values, not the rounded display. The worksheet orders exact priority ties by case-sensitive label and reports ties, including at the cutoff. This fallback makes offline examples repeatable and is not presented as an official tie rule.

## Provenance and verification

- [U.S. Census Bureau computation method](https://cdn.www.census.gov/topics/public-sector/congressional-apportionment/about/computing.html) gives the allocation rule.
- [2020 Census Table 1](https://www2.census.gov/programs-surveys/decennial/2020/data/apportionment/apportionment-2020-table01.pdf) is the public federal source for the 50 population/representative rows in `census2020.csv`. The United States Census Bureau is the data source and does not endorse the worksheet. The table's 331,108,434 persons and all 50 allocations reproduce exactly; District of Columbia and territories are not entries in that table.
- [Official priority values](https://www2.census.gov/programs-surveys/decennial/2020/data/apportionment/2020PriorityValues.pdf#page=8) identify Minnesota's eighth seat as number 435. [Official Table B1](https://www2.census.gov/programs-surveys/decennial/2020/data/apportionment/apportionment-2020-tableB.pdf) identifies New York's 27th as first unawarded, number 436.
- Independent tests sort all candidate priority entries using geometric means and compare the complete 385-award sequence, in addition to exact tie and validation controls.

The implementation and tests are MIT-licensed. The Census statistics are source-attributed U.S. federal public-domain data.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
