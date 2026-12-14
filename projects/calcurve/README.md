# CalCurve v0.1.0

CalCurve gives lab teams and students an auditable polynomial fit for a calibration dataset. It reads a two-column CSV, estimates the response curve, and reports coefficient standard errors and residual diagnostics with an input fingerprint. Reviewing an imported curve no longer requires guessing how a spreadsheet rounded its coefficients or noticing an out-of-range prediction by eye.

```sh
python -B calcurve.py pontius.csv --predict 1650000 --predict 3100000
python -B -m unittest discover -v
```

Use `x,y` as the CSV header and choose polynomial degree 1–4 with `--degree`. Coefficients are ordered from the constant term through ascending powers of the original predictor unit. The solve uses exact rational arithmetic and retains exact coefficients alongside printed decimals. Prediction outside the measured x range returns null instead of extrapolating. `--require-interpolation` emits the same report and exits 1 for any rejected prediction; malformed or rank-deficient input exits 2. This is an ordinary, unweighted least-squares fit. Its coefficient standard errors follow the usual equal-variance residual model and do not replace uncertainty budgets, drift/tare correction, traceability or calibration certificates.

The package includes unchanged [NIST Pontius load-cell observations](https://www.itl.nist.gov/div898/strd/lls/data/LINKS/DATA/Pontius.dat) and an exact two-column transcription. The 40 measurements independently reproduce all three [NIST-certified coefficients and standard errors](https://www.itl.nist.gov/div898/strd/lls/data/Pontius.shtml), residual standard deviation 0.000205177424076185, and R² 0.999999900178537. An independent exact determinant calculation validates the entire coefficient vector. The supplied 1,650,000 example is in range; 3,100,000 lies beyond the measured observations and is rejected.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT code. P. Pontius and NIST/ITL Statistical Reference Datasets are credited for the public benchmark.
