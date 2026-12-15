# VariancePartition v0.1.0

Separate observed differences within groups from differences between their means. VariancePartition gives exact group means and a descriptive one-way sums-of-squares decomposition. It is useful for checking laboratory summaries and classroom calculations; it does not conduct hypothesis tests or justify causal conclusions.

Run `python3 -I -B variancepartition.py EXAMPLE.json`. Supply a JSON object with at least two nonempty groups of comparable observations. Measurements can be integers or quoted exact fractions or decimals. Output fractions preserve input precision. If all observed values are identical, the between share is null. Invalid input exits 2 without emitting JSON.

The fixture transcribes 15 resistor measurements from the [NIST Engineering Statistics Handbook ANOVA example](https://www.itl.nist.gov/div898/handbook/prc/section4/prc423.htm). The sums of squares reproduce the published rounded 27.897 between, 17.452 within, and 45.349 overall. An independent pairwise-squared-difference identity verifies 150 generated unbalanced groups with a common 10^18 offset.

ATHOS mathematical research, 2026-12-15 11:10:07 UTC. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT; NIST measurements separately credited.
