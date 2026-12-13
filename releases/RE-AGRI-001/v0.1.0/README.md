# ThermalHarvest v0.1.0

ThermalHarvest calculates growing degree days from daily minimum and maximum temperatures. It never invents missing station readings: when a day is absent, it reports the entire possible heat accumulation range and distinguishes the first date a target could have been met from the first date it was definitely met by.

**Who it helps:** growers, extension educators, and students comparing heat accumulation under a declared crop-temperature method. A milestone in this worksheet is not a prediction of field conditions; choose a locally applicable model and threshold.

## Run

Use Python 3.10+ and a CSV with header `date,tmin_f,tmax_f`. Supply an inclusive observation window. Omit dates with no readings. Daily lows and highs are Fahrenheit; no hourly, station, or external data are inferred. No third-party packages or online services are required.

```sh
python thermalharvest.py example.csv --start 2026-05-01 --end 2026-05-04 --threshold 40
python -m unittest -v
python package.py /tmp/ThermalHarvest.zip
```

The illustrative four-day example gives 41 to 77 °F·days, with one missing day. The 40-unit threshold was possible on May 3 and certain by May 4. The first crossing is therefore bounded between those dates, not assigned one exact date. Dates are illustrative; the first two temperature pairs implement the published worked examples.

## Method and references

Clamp each daily temperature to the declared [base, cap], average the two and subtract the base. Defaults (50°F and 86°F) are the NWS capped corn convention, not generic for all species. Missing days independently contribute from 0 through cap minus base. Summing those bounds is exact for possible completions conditional on that method. There is no probability model; the output bounds do not include sensor bias or uncertainty in the crop maturity target. Actual plant growth also depends on factors outside this worksheet.

- [NOAA/NWS Western Region technical memorandum 215, spreadsheet 9](https://preview.weather.gov/media/wrh/online_publications/TMs/TM-215.pdf#page=28): 89°F/43°F clip to 86°F/50°F; independent manual credit is 18.
- [University of Minnesota Extension worked 66°F/50°F example](https://blog-crop-news.extension.umn.edu/2019/05/key-factors-for-evaluating-corn-stand.html): 8 heat units when the low is at or below 50°F.
- [NWS NOWData definitions](https://www.weather.gov/bgm/helpnowdata): corn growing degree-day application and 50/86 thresholds.

The source and tests are available under MIT so users can audit the missing-data policy, reproduce the outputs, and adapt the workflow.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
