# SolarSpan v0.1.0

SolarSpan helps renewable-energy analysts qualify solar resource inputs before a model run. It checks that two saved NASA POWER products cover the same location, UTC dates, and source collection. It compares the sum of 24 hourly solar energy values against the separately retrieved daily NASA POWER value. Missing hours or mismatched days are reported, and they block a complete-period total.

```sh
python -B solarspan.py atlanta-hourly.json atlanta-daily.json --require-match
python -B -m unittest discover -v
```

The tool accepts the `ALLSKY_SFC_SW_DWN` parameter in official POWER hourly and daily point JSON. Request `time-standard=UTC` for both. The retained files declare Wh/m² per hour and kWh/m²/day respectively; dividing the complete hourly energy sum by 1,000 puts it in the daily unit. The reports keep input SHA-256, grid point, accepted hours, missing-hour list, and a separate subtotal even when a full-day number cannot be issued. A measured zero is distinct from a null or the provider's fill value. `--require-match` emits the report and returns exit 1 on any mismatch or gap; invalid source structure exits 2.

NASA POWER's [hourly guide](https://power.larc.nasa.gov/docs/services/api/temporal/hourly/) and [daily guide](https://power.larc.nasa.gov/docs/services/api/temporal/daily/) describe the source and time conventions. The included unmodified Atlanta files cover June 17–23, 2024. All 168 hours and 7 daily products reconciled within 0.000120 kWh/m²; the hourly-derived week total was 50.830210 kWh/m². Independent decimal aggregation matched the report. These are two releases from the same model collection, not independent ground observations or a solar-generation guarantee. SOURCE.txt gives exact request provenance.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT code. Solar inputs from the NASA Langley Research Center POWER project funded through the NASA Earth Science/Applied Science Program.
