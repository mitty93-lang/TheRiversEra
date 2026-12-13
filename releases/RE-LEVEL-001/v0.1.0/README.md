# LevelLedger v0.1.0

LevelLedger reviews an existing differential-leveling record. It follows the recorded backsights and foresights, compares the calculated end elevation with a known end elevation, and reports the signed discrepancy against the selected closure limit. It can show a separate distance-weighted arithmetic balance on a passing record.

Use it to teach line closure, review civil survey records, or compare the arithmetic of two tolerance rules. It does not identify a survey's classification or certify fieldwork. It does not implement NGS field procedures, geodetic corrections, or full USGS gage-station acceptance; its output concerns the selected numerical closure test alone.

## Run

Python 3.10+; no dependencies, network or instruments. Supply one CSV row per recorded setup, in order, with columns `from,to,backsight_m,foresight_m,distance_m`. Use recorded cumulative route segments per setup in meters and use verified start/end elevations in the same datum. To close back at the start, provide the same ending elevation.

```sh
python levelledger.py example.csv --start-m 100 --end-m 100.5 --criterion distance --mm-per-sqrt-km 3 --balance
python -m unittest -v
python package.py /tmp/LevelLedger.zip
```

Distance mode uses the chosen coefficient in mm/√km multiplied by √(total km). For the separate `usgs-gage` arithmetic mode, omit the coefficient; the limit is 0.003 × √(setup count) ft capped at 0.015 ft and converted using 1 ft = 0.3048 m. That policy is specific to the cited publication. Each change is backsight minus foresight. Closure is measured-minus-known elevation, with limits tested using exact rational squared comparisons before display rounding. On a passing record, requested balancing allocates the negative closure error proportional to segment distance; it does not overwrite the original values or establish an adjusted datum.

## Verification

- [NOAA Manual NOS NGS 3, worked tolerance example](https://www.ngs.noaa.gov/PUBS_LIB/Geodeticleveling_nos_3.pdf#page=132) obtains 3.79 mm from 3 mm/√km over 1.60 km. LevelLedger gives 3.794733192 mm. The illustrative input rows, not from NOAA, give +3.0 mm closure error, with a final arithmetic balance of exactly 100.5 m.
- [USGS Levels at Gaging Stations](https://pubs.usgs.gov/publication/tm3A19) specifies the setup-count formula and absolute cap. Independent float arithmetic checks both sides of the cap, and exact-fraction tests check equality and one-micrometer exceedance at the distance limit.
- Regression covers reversal, malformed/disconnected logs, closed-circuit elevations, correction sums, and refusal to balance a failing record.

The MIT source and tests make the arithmetic and all decision thresholds reproducible.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
