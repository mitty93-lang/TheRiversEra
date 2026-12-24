# ATHOS Numerical Methods Workbook v0.2.0

## About
A local mathematics workbench for numerical-methods classes. Compare exact rational panel integrals on supplied ordered samples, assess convergence against known reference values, and run integrated polynomial refinement experiments with exact analytical integrals. Students can inspect how mesh size, interpolation and expected error reduction interact. No external data, account, or network required.

## Quick start
Extract the ZIP. Python 3.10+:
```
python numerical_workbook.py workbook-example.json
python -B -m unittest -v
```
The included example analyzes supplied samples, an existing refinement worksheet, and the polynomial x^4 on [0,1]. Its exact integral is 1/5 and the mixed quadratic-panel error at two panels is 1/120. The JSON report includes all levels, individual errors, and convergence comparisons. Save the output with shell redirection when desired.

## Input and output reference
A workbook is a JSON object containing three lists: sampled, refinement, polynomial_studies. Supply 1–32 jobs total.
- sampled: each object has samples, an array of 2–1000 increasing [coordinate,value] pairs of exact rationals. Output linear trapezoid and mixed quadratic estimates, their difference and interval panel details.
- refinement: each object supplies reference, expected_order (1–12), relative_slack (0 to less than 1), and levels (3–100 entries containing decreasing positive h and approx). Output exact errors, approximate observed orders, and exact tolerance-band statuses.
- polynomial_studies: coefficients in ascending power order, start, end, panels (3–12 strictly increasing even counts, 2–998), relative_slack. Coefficients (degree 0–4) and endpoints use bounded exact numbers. The workbook generates uniform samples, computes the analytical integral independently of quadrature, assesses both rules at each level, and reports errors and observed order. Trapezoid comparison expects order 2, mixed quadratic expects order 4 for uniform even panels. Exact results have separate statuses; an outside-order-band result is a mathematical finding, not a file error.

Strings such as "3/7" specify rational values; integers are supported. Floats are rejected. Invalid workbooks exit 2 without a partial report. For very large numerators or denominators the underlying refinement worksheet rejects values beyond its supported bounds. See the original component READMEs inside the retained source archives for detailed constraints. Worksheet comparisons are educational, not physical-system validation or forecasts.

## Verification and reproducibility
Compare SHA256SUMS. Rebuild with `python package.py ../rebuilt.zip`. The two canonical original component archives are included exactly. Verify their own manifest and run their original test suites after extracting them to separate directories. This workbook also has independent analytic tests of quartic and cubic integrals and convergence, error handling, and the CLI.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
See LICENSE-SYNTHICSOFT-ATTRIBUTION for first-party attribution requirements and LICENSE / LICENSE-LEGACY-MIT for existing grants. 
