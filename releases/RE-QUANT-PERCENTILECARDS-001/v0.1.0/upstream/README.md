# QuantileBench v0.1.0

Compare three established sample percentile conventions side by side. QuantileBench uses exact rational arithmetic to show when a discrepancy comes from the definition rather than rounding. It is suitable for teaching and comparing statistical reports.

    python quantilebench.py --p 0.25 0 10 20 30
    python -m unittest -v

The example gives 0, 7.5 and 25/6 under types 1, 7 and 8 respectively. Type 1 uses the empirical inverse distribution; types 7 and 8 interpolate at distinct plotting positions. Probabilities are decimals from 0 to 1. This is a descriptive worksheet, not a confidence interval.

[Hyndman and Fan (1996)](https://doi.org/10.1080/00031305.1996.10473566) define the three methods. Independent tests compare type 7 to Python's inclusive quantiles and type 8 to known plotting-position knots. Requires Python 3.10+. No external inputs or network calls.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
