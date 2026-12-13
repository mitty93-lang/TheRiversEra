# DewMargin v0.1.0

**The Rivers Era · Building measurement and applied meteorology · RE-MOIST-001**

Compare a measured surface temperature with the dew point of nearby air, and check whether declared instrument tolerances are wide enough to make a nominal result ambiguous. Use it to triage indoor window, wall, display-case or equipment-surface measurements. This is an offline measurement worksheet, not a mold, frost, building-code or remediation assessment.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Run an example

```sh
python dewmargin.py spot 90 50 69 --unit F --air-tol .5 --rh-tol 2 --surface-tol .5
python dewmargin.py batch surface-example.csv --unit F --air-tol .5 --rh-tol 2 --surface-tol .5
python -m unittest -q
```

The spot command takes air temperature, percent relative humidity, and surface temperature. The batch command reads `id,air_temperature,relative_humidity_pct,surface_temperature`. Supply Celsius or Fahrenheit explicitly; temperature tolerances use that unit and the humidity tolerance is in **percentage points**. The model uses the full tolerance extremes, not a probability distribution or confidence interval. If a temperature or inferred water dew point leaves the supported −45 to 60 °C model range, the tool rejects the row. Sub-freezing surfaces get a phase note because the tool does not calculate frost point.

The result gives nominal dew point, an endpoint interval, nominal surface minus dew point, an interval for that margin, and the relation. A positive margin interval is entirely above dew point, a negative interval is entirely below, and a margin containing zero overlaps. Readings are local; air and surface must represent the same conditions.

## Evidence

- [WMO Guide to Instruments and Methods of Observation, humidity chapter](https://www.weather.gov/media/epz/mesonet/CWOP-WMO8.pdf#page=119) gives water-phase saturation vapor-pressure coefficients 17.62 and 243.12. Independent bisection against the saturation vapor-pressure equation matches the analytic inversion.
- [NOAA/NWS dew-point example](https://www.weather.gov/tbw/dewpoint) pairs 90 °F air at 50% RH with about 69 °F dew point. The CLI computes 68.86 °F. The accompanying 69 °F surface temperature and instrument tolerances are illustrative additions, not source data.
- The example's nominal surface margin is +0.14 °F, but the declared instrument tolerances give −1.97 to +2.28 °F. Report it as overlapping, not confidently above.

See the JSON output and test record in the ZIP. Python 3.10+ and MIT source. Rebuild using `python package.py rebuilt.zip`.
