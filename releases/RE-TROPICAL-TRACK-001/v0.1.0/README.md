# TrackFolio v0.1.0

TrackFolio helps weather-history researchers and educators find the official record for a past cyclone without reviewing thousands of rows. It checks the HURDAT2 block structure and selected track, reads the storm by permanent ID, and reports peak wind, minimum central pressure, explicitly marked landfalls, and missing observations. Off-cycle records retain their exact time and storm status.

```sh
python -B trackfolio.py sandy.hurdat2 AL182012
python -B -m unittest -v
```

Python 3.10+, standard library, local file input. Supply an official HURDAT2 archive or a complete byte-preserved storm block and its permanent identifier. The output is JSON with source digest, count, start/end fixes, peak ties, pressure, landfall events, and approximate center-track distance. The distance sums great-circle point-to-point distances, not the physical traveled path. Missing HURDAT2 pressure is treated as unknown. TrackFolio does not infer landfalls from the geometry and does not provide real-time conditions or forecasts.

**Benchmark.** We ran against the exact NOAA Atlantic HURDAT2 1851–2025 revision for 23 September 2026: 7,071,568 bytes, SHA-256 `75202780ce56c8458f16fbef5fb8a026b99b00878dbb95c458211b3e6ef125b4`. The full file contained 1,988 storm headers. Sandy matched between the full input and its shipped 45-fix excerpt: 100 kt peak, 940 hPa minimum, three explicitly marked landfalls. The 29 October 2012 23:30 UTC New Jersey landfall retains its post-tropical status, 70 kt wind and 945 hPa in the HURDAT2 record, NOAA's separate ATCF file, and the written NOAA report. ATCF is a separately published representation of the same NOAA analysis, not a separate measurement. A preserved 1851 block checks 14 missing pressure records rather than reporting zero pressure.

[Official Atlantic archive](https://www.nhc.noaa.gov/data/hurdat/hurdat2-1851-2025-092326.txt) · [HURDAT format](https://www.nhc.noaa.gov/data/hurdat/hurdat2-format-atlantic.pdf) · [Sandy NOAA report](https://www.nhc.noaa.gov/data/tcr/AL182012_Sandy.pdf) · [Original ATCF gzip](https://ftp.nhc.noaa.gov/atcf/archive/2012/bal182012.dat.gz). Data source: NOAA National Hurricane Center. The ATCF gzip is unmodified; SHA-256 `091211ca59f523e5add8e85711cdc931ade7a730ecb165ed45f38bf30fad8361`.

Software created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
