# FlowLedger v0.1.0

FlowLedger converts a saved USGS daily-discharge export into an auditable water-volume report for watershed analysts, students, and hydrology data stewards. It identifies missing/unapproved days, integrates observed flow, and computes the lowest strict rolling-window mean. A complete interval total appears only when every day is approved and numeric.

```sh
python -B flowledger.py potomac.rdb 01646500 2024-01-01 2024-01-31
python -B -m unittest -v
```

Use Python 3.10+ with no third-party dependencies. Input is a USGS NWIS RDB export containing one 00060 discharge / 00003 daily mean series with qualifiers. Specify the exact USGS station and inclusive civil dates. The optional `--rolling` sets the consecutive-day window. JSON outputs give the accepted count, individually explained gaps, observed acre-feet, complete interval acre-feet, average discharge, highest daily mean, and the lowest valid rolling mean (earliest on ties). No interpolation or access to external services. Volume uses the daily mean multiplied by the nominal 86,400-second day; it is a daily accounting convention, not an instantaneous hydrograph integration. Negative flows are outside this version's nonreversing-river scope. USGS values are reused under its [data policy](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits).

[Primary station](https://waterdata.usgs.gov/monitoring-location/USGS-01646500/) · [Exact daily data request](https://waterservices.usgs.gov/nwis/dv/?format=rdb&sites=01646500&startDT=2024-01-01&endDT=2024-01-31&parameterCd=00060&statCd=00003)

Benchmark: 31 USGS-approved daily means from the Potomac River at Little Falls, Jan 2024. Independent AWK sum 688,460 cfs-day units yields 59,482,944,000 ft³, or 1,365,540.495868 acre-ft; independently checked rolling minimum 6,481.428571 cfs for the seven days through Jan 8. The highest reported daily mean was 68,600 cfs on Jan 11; this is not an instantaneous flood peak. Tests cover incomplete/provisional input and unusual records.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
