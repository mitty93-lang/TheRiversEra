# ATHOS Covariance Workbook v0.2.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | The Rivers Era, ATHOS research tranche 2

This is an offline educational uncertainty workbook for jointly reported affine quantities. Enter a fixed list of measurement values and their mathematical covariance, describe each output by sensitivity coefficients, and calculate each result, its exact variance, the complete covariance between all outputs, and contrasts using those correlated results. This helps students distinguish uncertainty in individual reports from uncertainty in their differences and combinations.

## Quickstart

Python 3.10+, standard library. Extract and run:

```sh
python -B covariance_workbook.py workbook-example.json
python -B variance.py example.json
python -B -m unittest discover -v
```

The example difference has variance 1/50, the mean has variance 7/200 and their covariance is zero. Their difference has variance 11/200. Exact fractions are retained; standard uncertainties are exact square roots where rational and labeled decimal approximations otherwise. The original single-output workbench remains intact.

## Worksheet format

Supply inputs (name and bounded decimal string value), a symmetric positive-semidefinite covariance matrix in matching order, outputs (name, unit, offset, sensitivity vector), and contrasts (name, dictionary of output weights). Inputs/outputs are limited to 24 each; contrast weights use like output units and must be nonzero. All numbers are bounded decimal strings as in the original workbench. Covariance entries have the implied products of the corresponding quantity units; dimensional consistency of supplied sensitivities is the author's responsibility.

Output contains the native exact estimate, diagonal and cross variance components for each output, symmetric output covariance matrix, rank, and each contrast's composed sensitivities and variance. The program independently checks each diagonal using the original native result, verifies output covariance positive semidefiniteness and exact contrast equivalence. Input SHA-256 links results to the worksheet. 81 independent reference cases enumerate signed shocks and compare all joint variances and contrast variances.

This is a mathematical educational worksheet for supplied assumptions, not instrument calibration, metrology certification, clinical analysis, or physical-system qualification. No network or equipment access.

Original MIT license and notice preserved. New first-party material includes the exact Synthicsoft attribution license.
