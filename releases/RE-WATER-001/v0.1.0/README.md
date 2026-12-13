# RoofReserve v0.1.0

**The Rivers Era | Civil water budgeting | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC**

RoofReserve replays daily precipitation and outdoor, non-potable demand against a roof-fed tank. It provides a volume ledger, compares collection timing assumptions and identifies days where a selected reserve leaves demand unmet. No external calls or hardware controls.

## Quick start

```sh
python roofreserve.py example-week.csv --area 75 --capacity 400 --reserve 50 --flush 10 --summary
python -m unittest -q
```

Python 3.10 or newer; standard library only. The seven-day illustrative scenario yields 900 L gross roof runoff, 700 L net capture before tank overflow, 240 L overflow, and 460 L of 700 L demand served. Three days have shortages; the longest shortage streak is two days. The complete [reference result](EXAMPLE-RESULT.json) includes assumptions and an exact zero balance residual.

## Bring your records

CSV header: `date,precip_mm,demand_l`. Use consecutive local calendar dates in YYYY-MM-DD order, including explicitly entered dry days. A missing rain value does not mean zero. Input depths are millimeters; daily demand is liters; roof area is the horizontal effective catchment area in m². Use public or authorized records and verify station identifiers, dates, units and data flags before normalizing. [NOAA NCEI Daily Summaries](https://www.ncei.noaa.gov/access/search/datasets/daily-summaries/) provides a starting point for station precipitation; this version reads only the normalized three-column CSV, not raw NOAA exports.

`--capacity`, `--reserve`, `--initial`, and `--flush` are liters. Initial volume defaults to reserve; capacity must be at least initial volume. The default `--efficiency 0.8` is a scenario parameter. Efficiency captures general collection losses; any explicit `--flush` is an additional diversion after efficiency. Avoid counting the same loss twice. Flush approximates one diversion per wet day, not one per storm.

Collection before demand is the default. Set `--timing after` to compare the same rainfall arriving after each day's draw. These are alternate timing conventions, not exact intraday bounds. Omit `--summary` for the daily ledger. Decimal fields are emitted as exact JSON strings.

## Check the model

One millimeter over one square meter equals one liter. The collection formula follows the [U.S. Department of Energy’s rainwater harvesting review](https://www.energy.gov/cmei/femp/rainwater-harvesting-systems-technology-review). The example rainfall and demand are hypothetical, not observations. Each simulated day reconciles opening storage + gross capture potential with served demand + closing storage + collection loss + diversion + overflow. Capacity applies whenever water enters the tank; planned withdrawal cannot go below the reserve.

This volume model does not estimate water quality, determine potability, predict storms, model pipe or gutter flow limits, validate compliance, or specify an installation. It omits tank leakage and evaporation unless those are accounted for in scenario inputs. Use multiple seasons and measured non-potable demand when comparing designs.

Original code is MIT licensed.

From this folder, rebuild the release archive with `python package.py ../RoofReserve-v0.1.0.zip`.
