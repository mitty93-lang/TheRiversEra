# BreezeBand v0.1.0

Summarize how frequently archived wind observations fall into Beaufort force bands. The offline command takes timestamped measured speeds, preserves missing observations, and returns category counts with its source digest. This is for education and historical data QA, not navigation, hazard decisions, or forecasting. It is distinct from vector averaging: it classifies each speed independently.

Use Python 3.10+: `python -B breezeband.py duck-wind.csv`. Input has `utc,wspd_mps`; times must be increasing UTC minute labels. The historical speed converts by exactly 3600/1852 knots per m/s, rounds half-up to whole knots, then applies the thresholds from [NWS Portland](https://www.weather.gov/pqr/beaufort), where force 0 is 0 knots. Explicit missing fields are not calm. The rounding rule is this tool's stated reporting convention, not an estimate of actual wind near a boundary.

Benchmark: all 240 actual NOAA CO-OPS measured Duck, NC wind speeds from the canonical WindCompass source snapshot of 2024-03-20, projected to timestamp and m/s. Original source SHA-256 `2c2c0ef1f809e895d4b47b7798f3291d4f8396fa74440090ccbbd01c87edd230`; see [original retained source](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/9e37621af5d71fc167cc8d93d165215c15ccc1d8/releases/RE-WIND-OBS-001/v0.1.0/duck-20240320-wind.json) and [NOAA API](https://api.tidesandcurrents.noaa.gov/api/dev). Tests independently check knot conversions and NWS threshold examples.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. NOAA and NWS credited for data and reference. See LICENSE and NOTICE.
