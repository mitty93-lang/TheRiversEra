# CalibraWeft v0.1.0

**The Rivers Era · Measurement science · RE-METROL-001**

When you measure something, a single instrument reading hides the uncertainty behind it. CalibraWeft shows how repeat readings, instrument tolerances and shared errors contribute to the final number. It is for classroom labs, calibration worksheets and engineering reviews, and runs entirely offline.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Run a budget

Extract the release and run with Python 3.10 or later:

```sh
python calibraweft.py nist-mass.json
python calibraweft.py correlated-difference.json
python -m unittest -q
```

Supply the final nominal `estimate`, its `unit`, and an explicit `sensitivity` for each uncertainty component. Use `standard` when you already know a standard uncertainty (`u`); `rectangular` for a uniform tolerance around the estimate (`half_width`); and `repeat` with a list of independent `values` measured under the same conditions. Repeat-readings mode reports their mean and standard error; it does not silently replace your nominal estimate.

List correlations as pairs of component IDs followed by rho. Omitted correlations default to zero, meaning independence in this calculation. Sensitivities can be negative. For example, a common error can partly cancel when subtracting two readings. The tool checks that the full correlation matrix is feasible; independently plausible pairs may still be incompatible together.

The calculation uses first-order propagation, with a covariance factorization and an explicit coverage factor. It does not infer a confidence level, account for undocumented sources of error, or certify a laboratory calibration. Near-singular correlation matrices use a 1e-12 check on dimensionless factorization residuals. For nonlinear models, the input sensitivities apply at the chosen estimate.

## Evidence

- [NIST Technical Note 1297 Appendix A](https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-appendix-law-propagation-uncertainty) defines the propagation and repeated-observation formulas.
- [NIST Technical Note 1297 reporting example](https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-7-reporting-uncertainty) provides the public nominal 100 g example. Running the CLI with the published estimate and reported combined standard uncertainty reproduces 0.00070 g expanded uncertainty at factor 2. The example does not publish the underlying component budget; the fixture does not invent it.
- The independent two-reading calculation gives variance 0.02 mm² for the correlated difference and 0.08 mm² when ignoring correlation, checked against the CLI.

See `TEST-RESULTS.txt` and the two example-result JSON files. Rebuild with `python package.py rebuilt.zip`. Source is MIT; linked references retain their own terms.
