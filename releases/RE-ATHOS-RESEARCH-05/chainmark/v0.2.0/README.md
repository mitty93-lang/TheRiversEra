# ATHOS ChainMark Workbook v0.2.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## About
ChainMark is an exact rational mathematics workbook for classroom finite-state chains. The original ChainMark computes each successive probability distribution under a supplied transition matrix. This integrated workbook adds expected sampled visits, expected transition counts, first arrival to a named target set, the cumulative arrival probability, probability of surviving without an arrival, mass remaining in each unarrived state and conditional mean arrival step. It lets students distinguish being at a target at the end from having visited it at any earlier step, with no rounding or simulation noise.

## Quick start
Extract the ZIP. Python 3.10+, no dependencies:
```
python chain_workbook.py workbook-example.json
python -B -m unittest -v
```
The included example runs the existing chain and reports exact fractions at each step. The result also identifies how much initially or subsequently enters its last named state for the first time. See WORKBOOK-EXPECTED.json for its exact output.

## Input
Supply JSON containing chain and targets. Chain retains the original fields: states (1–12 distinct short names), start (probability row), transition (one row per state), steps (0–30). Use nonnegative exact rational strings with each probability row totaling one. targets lists one or more distinct declared states. Initial target mass contributes to first arrival at step zero. Expected sampled visits include time zero and final time; total expected visits equals steps + 1. Expected transition counts cover only steps transitions, and total equals steps. First arrival can happen once; the remaining unarrived distribution excludes targets. The conditional mean arrival is conditional on arriving by the finite horizon, null if no arrival is possible during it. This is an educational mathematical calculation on invented state probabilities, not a model calibrated for any live process. Invalid input exits 2.

Original CLI: `python chainmark.py example.json`.

## Reproducibility
The original public component ZIP is embedded exactly. Run `sha256sum -c SHA256SUMS`, the tests and `python package.py ../rebuilt.zip`. Four integrated tests include 320 finite two-state classroom configurations and 3,968 independently enumerated weighted paths; six original tests are retained. See PROVENANCE.md for source and rights. First-party attribution grant accompanies the original MIT grant.
