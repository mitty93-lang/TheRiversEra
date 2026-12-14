# TideTrace v0.1.0

TideTrace lets coastal data analysts and instructors compare recorded water levels with astronomical tide predictions on the same six-minute grid. It aligns timestamps, calculates observed-minus-predicted residuals, and marks exact time spans when the residual meets a threshold. It tells reviewers which readings were excluded before any averages are used.

```sh
python -B tidetrace.py sf-observed.json sf-predicted.json sf-manifest.json --allow-preliminary
python -B -m unittest discover -v
```

Save both [NOAA CO-OPS API exports](https://api.tidesandcurrents.noaa.gov/api/dev) for the same station, metric datum and GMT time interval. Record those settings and input SHA-256s in a manifest modeled on the included one. The observation file carries station identity; because the prediction file lacks station and datum fields, the manifest identifies and binds the retained inputs but does not independently certify their selection. The archive includes exact original requests in SOURCE.txt. Use `--require-complete` to receive exit 1 if the full grid was not accepted. Malformed input exits 2.

Under [NOAA's data flag definitions](https://api.tidesandcurrents.noaa.gov/api/dev/responseHelp.html), preliminary sample count is distinct from an inferred verified observation. TideTrace admits only verified, non-inferred observations by default, excludes tolerance-flagged records, and requires an explicit switch to include labeled preliminary observations. Runs break at any missing or excluded six-minute point; run duration is elapsed time from first to last included sample, not continuous exposure. This is a historical data-analysis and reproducibility tool, not navigation guidance, a prediction service or a claim about the cause of water-level departures.

The authentic San Francisco archive covers February 4–5, 2024. The files returned 480 preliminary observations and 480 predictions, all of which paired under the explicit preliminary switch. The average residual was +0.461050 m, the median +0.450000 m, and maximum +0.800000 m at 02:12 UTC February 5. An independent Decimal join reproduces the summary. Invalid flags, mismatched data hashes and missing points are checked explicitly.

NOAA CO-OPS is credited for public water-level and tide forecasts. Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT license applies to original code.
