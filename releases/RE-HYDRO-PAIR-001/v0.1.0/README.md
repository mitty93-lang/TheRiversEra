# GaugeTandem v0.1.0

Compare two historical USGS stream gauges on the exact dates both supplied usable daily measurements. GaugeTandem helps watershed analysts, environmental data stewards and students check whether a date-aligned comparison has enough usable data. The report keeps absent, blank, provisional, estimated and unfamiliar qualifiers separate, so an excluded observation never silently becomes a zero.

```sh
python -B gaugetandem.py 01638500.rdb 01638500 01646500.rdb 01646500 2024-02-01 2024-02-29
python -B -m unittest -v
```

Use Python 3.10+ offline. Supply saved USGS NWIS RDB daily discharge exports separately for each gauge: parameter 00060, mean statistic 00003. Output is cubic feet per second, with all expected dates listed, usable pairs, paired means, mean signed right-minus-left difference and largest paired absolute difference. By default only approved non-estimated values enter the paired metrics. `--include-approved-estimates` includes USGS `A,e`; provisional values never enter. Same-date deltas do not infer flow travel time, jurisdictional allocations or tributary contributions. The tool does not forecast or provide flood decisions.

**Benchmark.** February 2024 yielded 29 of 29 usable pairs from USGS Potomac gauges [01638500 Point of Rocks](https://waterdata.usgs.gov/monitoring-location/USGS-01638500/) and [01646500 Little Falls](https://waterdata.usgs.gov/monitoring-location/USGS-01646500/): mean right minus left +1,848.620690 ft³/s, mean absolute difference 2,200.344828 ft³/s. The test verifies all 58 values and station qualifiers against an independently read, unmodified USGS dual-site JSON export and recomputes summaries using exact decimals. The exports represent the same published hydrological record, not independent measuring instruments at one point.

Primary inputs (original USGS files): [Point of Rocks RDB](https://waterservices.usgs.gov/nwis/dv/?format=rdb&sites=01638500&startDT=2024-02-01&endDT=2024-02-29&parameterCd=00060&statCd=00003), [Little Falls RDB](https://waterservices.usgs.gov/nwis/dv/?format=rdb&sites=01646500&startDT=2024-02-01&endDT=2024-02-29&parameterCd=00060&statCd=00003), [dual-gauge JSON](https://waterservices.usgs.gov/nwis/dv/?format=json&sites=01638500,01646500&startDT=2024-02-01&endDT=2024-02-29&parameterCd=00060&statCd=00003). See the checksum manifest and [USGS Daily Values service guide](https://waterservices.usgs.gov/docs/dv-service/daily-values-service-details/).

Software created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
