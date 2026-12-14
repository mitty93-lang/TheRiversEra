# WindCompass v0.1.0

WindCompass helps environmental researchers and students summarize saved wind observations without averaging compass degrees as ordinary numbers. It produces a scalar mean speed, a speed-weighted resultant, and an unweighted direction mean for each window. It shows where the underlying observations are missing, flagged or unsuitable for a direction estimate.

```sh
python -B windcompass.py duck-20240320-wind.json duck-manifest.json --require-complete
python -B -m unittest discover -v
```

Save a six-minute [NOAA CO-OPS API wind response](https://api.tidesandcurrents.noaa.gov/api/dev) using metric units and GMT. The response does not encode those query settings. Record them, station, start and excluded end, and the exact response SHA-256 in a small manifest modeled on the supplied one. Use `--block-minutes 60`, 180, 360 (default), or 1440. The result distinguishes legitimate calm from missing speed or direction and reports masked values, gaps, and exact sample counts. Calm contributes a zero vector without pretending to provide a bearing; equal opposite bearings yield no direction. `--require-complete` writes the report and exits 1 if any block has an exception; invalid inputs exit 2.

The measurements are snapshot data, not forecasts or navigation advice. The [NOAA wind averaging guide](https://www.ndbc.noaa.gov/faq/wndav.shtml) describes scalar and vector methods; direction here is the meteorological **from** bearing, clockwise from true north. The report exposes both weighting conventions without confusing scalar speed with resultant magnitude. Partial windows are labeled, never silently filled.

The included unmodified [Duck, NC, station 8651370 response](https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?begin_date=20240320&end_date=20240320&station=8651370&time_zone=gmt&units=metric&format=json&application=RiversEraResearch&product=wind) contains 240 measured observations on March 20, 2024. The first six-hour block had scalar mean 9.331667 m/s versus resultant 9.265200 m/s from 227.200123° true. Independently evaluated complex arithmetic reproduces all four complete windows.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT license applies to original code. NOAA National Ocean Service CO-OPS is credited for the original station observations and NOAA NDBC for method documentation.
