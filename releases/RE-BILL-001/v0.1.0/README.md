# DegreeBill v0.1.0

DegreeBill turns a saved NOAA daily weather export and a facility's billing dates into heating and cooling degree-day inputs. Facility managers and energy analysts can align weather to actual bill periods before comparing energy use, review suspect days, and reproduce the weather side of an analysis without sharing utility bills or contacting a provider from the software.

```sh
python -B degreebill.py noaa-central-park-2024.csv example-bills.csv --require-complete
python -B -m unittest discover -v
```

Export NOAA Daily Summaries in **standard units (°F)** with station, date, TMAX, TMIN, and attributes. Give each bill an ID, a start date, and an excluded end date in `bill_id,start,end_exclusive` CSV. The header and types enforce the data format; the source file itself does not certify its temperature unit. A nonempty NOAA quality flag, missing day, missing extrema, or unusable value produces a review entry and a null certified-period total; observed-only subtotals remain separate. The strict switch emits the report and exits 1 when a bill is incomplete, or 2 for invalid inputs. Each JSON result carries both input SHA-256s. Reports are weather inputs, not bills, energy baselines, or savings estimates.

The included real [NOAA NCEI GHCN-Daily export](https://www.ncei.noaa.gov/access/services/data/v1?dataset=daily-summaries&dataTypes=TMAX,TMIN&stations=USW00094728&startDate=2024-01-01&endDate=2024-12-31&format=csv&units=standard&includeAttributes=true) contains all 366 days of 2024 for New York Central Park station USW00094728. Sample bill IDs and windows are illustrative and contain no utility data. The [EIA method](https://www.eia.gov/energyexplained/units-and-calculators/degree-days.php) takes the mean of the two daily extrema and uses 65°F by default; DegreeBill accepts an explicit alternative base. January: 868.5 heating and 0 cooling degree-days. July: 0 heating and 454 cooling degree-days. The cross-month February 15 to March 16 window includes February 29 and returns 617.5 heating degree-days. The tests independently recompute these outputs in doubled integer units from the retained NOAA export.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Code: MIT. NOAA NCEI is credited for the unchanged public US station data. Independent output; no agency endorsement.
