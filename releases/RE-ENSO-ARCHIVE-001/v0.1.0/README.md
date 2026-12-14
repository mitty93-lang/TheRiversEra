# SeasonWeave v0.1.0

Reconstruct historical warm and cold spans from saved NOAA Oceanic Niño Index data. Climate educators and data stewards can check the five-consecutive-season rule, detect missing records, and see when a qualifying span reaches the edge of the available data. The tool does not forecast or issue official ENSO classifications.

Run `python -B seasonweave.py oni-1996-1999.txt` with Python 3.10+. Supply a complete, chronological saved NOAA `SEAS YR TOTAL ANOM` table; input dates must be consecutive, including year transitions. A run needs five or more overlapping seasons with unrounded values at or beyond ±0.5 °C. The JSON gives dates, span size, extreme anomaly, boundary flags and input hash.

The 48 archived rows are an exact text selection from the [NOAA CPC ASCII series](https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt), source snapshot 23,075 bytes and SHA-256 `437ecb9a1775e8954a4cb88abbf52d6f436077b0e3799c637228d364768c14e8`. The CLI and an independent AWK scan both found 12 warm seasons, 1997 AMJ through 1998 MAM. The 18-season cold group reaches the excerpt boundary, so that is not a claimed end date. The [legacy ONI documentation](https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/oni/v5/) explains the historical rule; the legacy displayed values differ from the captured ASCII snapshot and are not silently merged. NOAA now uses RONI for operational monitoring.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. NOAA credited for source data. See LICENSE and NOTICE.
