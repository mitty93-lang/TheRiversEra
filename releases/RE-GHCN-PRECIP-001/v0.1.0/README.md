# RainMonth v0.1.0

Review saved precipitation months without mistaking incomplete observations for a dry month. RainMonth decodes NOAA GHCN-Daily PRCP rows and keeps each reading's measurement, quality, and source flags. It returns a complete total only when all days pass this tool's conservative inclusion rule. Otherwise it supplies the partial sum and an explicit missing complete total.

Run `python3 -I -B rainmonth.py OHARE-JAN2024.dly`. Supply ASCII 269-character GHCN-Daily precipitation lines only. Totals are integers in tenths of a millimeter. Missing sentinel values and nonblank quality flags are excluded from totals; nonblank measurement flags except T are held for review. T is a trace and retained as a zero numeric value with its label. Malformed input exits 2 with no JSON. This is archival QA, not flood forecasting or a substitute for climatological quality review.

The [NCEI format specification](https://www.ncei.noaa.gov/pub/data/ghcn/daily/readme.txt) documents these records. The two included January 2024 O'Hare subsets come from [the NOAA fixed-width station archive](https://www.ncei.noaa.gov/pub/data/ghcn/daily/all/USW00094846.dly) and [the separate NOAA station CSV export](https://www.ncei.noaa.gov/pub/data/ghcn/daily/by_station/USW00094846.csv.gz). All 31 dates, quantities and flags match across the two official formats. The month has 89.0 mm accepted precipitation, six trace days, and a 23.6 mm maximum. The same NOAA archive underlies both exports; this verifies format and arithmetic, not an independent instrument. Upstream snapshot hashes are in ACCEPTANCE.txt.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT; NOAA observations credited separately.
