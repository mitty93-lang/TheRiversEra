# ATHOS TrendGuard Studio v0.2.0

**Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC**

A local educational trend-analysis studio for comparing exact least-squares and median-slope line fits over multiple sets of classroom observations. Import a CSV, retain every observation, inspect residuals and single-row omission sensitivity, and export an auditable JSON report and printable scatter plots. The purpose is to explore how the same observations support different descriptive summaries, without deciding that a unusual observation is wrong or automatically excluding it.

This is the standalone expansion of TrendGuard from The Rivers Era ATHOS public research tranche 05. Its workflow differs from covariance propagation, numerical integration or polygon measurement: it fits observed paired values and examines sensitivity to omission of each row.

## Setup

Use Python 3.11 or later with standard library. Extract ZIP into a local writable directory. No installation, administrator permissions, account, network or external library is required. Substitute python3 or py -3 for python according to your OS. Preflight:

```
python --version
python studio.py --help
python -B -m unittest discover -v
```

Verify all distributed source files using `sha256sum -c SHA256SUMS`, or on any Python installation:

```
python -c "import hashlib,pathlib; p=pathlib.Path; assert all(hashlib.sha256(p(n).read_bytes()).hexdigest()==h for h,n in (l.split('  ',1) for l in p('SHA256SUMS').read_text().splitlines())); print('manifest OK')"
```

## Complete example

```
python studio.py study lesson.csv lesson-result
python studio.py verify lesson.csv lesson-result
```

Open lesson-result/report.html in a local browser and print if desired. Review lesson-result/study.json for exact values. The study command returns:

```json
{"action":"study","series":2,"source_sha256":"a0c00e19d6b0ac6853d9095419abfab0e81588acc8f9562fedaa0796d868ed93"}
```

The included CSV contains the original authored mathematical demonstration from the canonical v0.1.0 sample, plus its exact reference line for comparison:

```csv
series,x,y
original,0,1
original,1,3
original,2,5
original,3,7
original,4,42
reference,0,1
reference,1,3
reference,2,5
reference,3,7
reference,4,9
```

The original group's five observations produce least-squares slope 43/5, intercept -28/5, median absolute residual 33/5. Median-slope produces slope 2, intercept 1, median absolute residual 0. Omitting observation 5 for a separate sensitivity calculation changes the least-squares slope by -33/5 but the median slope by 0. The report keeps all observations in the principal fit and does not suppress any. The reference group is exactly y=2x+1 and both fitted lines reproduce it. The example is authored educational data, not a real instrument result.

Use your own CSV of classroom observations to create a differently named output folder. The output contains the exact source-byte SHA-256; keep the original CSV alongside the reports if you need reproduction or verification.

## Architecture and data flow

```text
local CSV (series,x,y)
          |
          v
studio.py: validate, group, preserve row order
          |
          +----> trend.py: exact native fit per series
          |
          +----> trend.py: refit each single-row omission
          |
          v
assemble full-fit residuals and slope changes
          |
          +----> study.json: exact results and source hash
          +----> report.html: static SVG and exact tables
          |
          v
verify: repeat from original CSV and compare both outputs
```

- studio.py owns CSV import, series navigation through the report, leave-one-out diagnostics, static visualization and deterministic output verification.
- trend.py is the unchanged canonical v0.1.0 exact fitting engine. Least squares minimizes squared vertical residuals; median slope uses median nonvertical pair slope and median residual offset as intercept. Both use Python Fraction. Exact arithmetic is retained for result values and only the SVG plotting coordinates are rounded.
- package.py rebuilds the source ZIP based on SHA256SUMS, no discovery of local studies.
- test_studio.py covers full CLI lifecycle and analytical reference lines; test_trend.py is the unchanged native test module.
- TrendGuard-v0.1.0.zip retains the exact upstream edition and its original grant.

## Command reference

| Command | Arguments | Result |
| --- | --- | --- |
| python studio.py study | CSV FOLDER | creates a new directory containing study.json and report.html, prints JSON receipt |
| python studio.py verify | CSV FOLDER | recomputes both reports, compares bytes, prints JSON receipt |
| python studio.py --help | none | lists commands |
| python studio.py study --help | none | command syntax |
| python studio.py verify --help | none | command syntax |
| python trend.py | WORKSHEET.json | original v0.1 exact JSON report |
| python package.py | OUTPUT.zip | new reproducible source archive and digest |

Exit 0 is successful completion, 2 indicates invalid arguments or handled invalid input, missing or unreadable paths, existing output folder, or verification mismatch. The studio accepts no optional flags other than standard argparse help. The native legacy worksheet accepts the original {"samples":[[0,1],[1,3]]} declaration and 2–200 samples, whereas the full study requires at least three rows per series for omission comparisons.

## Input and output schema

CSV UTF-8 header must exactly be series,x,y with three fields per row. Series name: 1–48 ASCII alphanumeric, underscore or hyphen characters beginning with alphanumeric. Use 1–8 series, each of 3–40 observations containing at least two distinct x values. File limit 100,000 bytes. x and y must be exact integer, decimal, or slash fraction strings, at most 32 characters and magnitude at most 1e9. Optional sign is permitted; exponent notation is not accepted. No missing cells or header changes. Quoted multiline fields are not supported. Repeated x values are permitted.

The JSON root contains schema (athos.trendguard.studio.v1), source_sha256 (64 hexadecimal characters), series (array in first occurrence order). Each series holds series (name), native, observations, leave_one_out. Native contains sample_count, pair_slopes, equal_position_pairs_skipped and least_squares/median_slope objects: slope, intercept, residual_median, median_absolute_residual and residual_mad (each exact rational string). Residual is observed y minus fitted y; MAD is the median absolute deviation from median residual. The observation holds row (one-based position within series), x, y, least_squares_residual, median_slope_residual. The leave_one_out row holds omitted_row, status, and both method slope changes (omitted-fit slope minus full-fit slope) only when status is defined. If removal would leave only one distinct x, status is undefined instead. The main fit always includes all original observations.

For the original group, one exact output fragment is:

```json
{"omitted_row":5,"status":"defined","least_squares_slope_change":"-33/5","median_slope_slope_change":"0"}
```

The JSON file contains all rows and both models. The HTML report embeds no code, external resources or live data; the SVG plot is accompanied by exact numeric tables for the same observations and differences. Browser graphical display is not separately qualified.

## Interpretation and troubleshooting

Select Studio for multi-series descriptive comparisons and printable sensitivity evidence. Select the original trend.py for one direct sample and no report artifacts. A large omission effect is a clue for classroom discussion; it is not a basis to remove points, infer causation or predict future values. Do not combine incomparable units or sample types into one series. x-axis and y-axis labels in the spreadsheet represent user-defined units; lines are visualized only over the observed x range.

An existing output folder is rejected: choose a fresh name. If disk writes fail partway through, inspect the directory and rerun into a new location. A verify mismatch can mean CSV bytes or saved report changed; restore the original study and compare again, rather than changing the output manually. Invalid CSV header or missing columns: use the included file as a template. If every x is the same, there is no fitted slope; choose actual different x positions rather than inventing values. A valid full fit may have undefined omission fits when x positions are sparse. The report retains this explicit status.

The source is local, single-process, no automatic deletion or copying, encryption, authentication, clinical, industrial-control or equipment claims. Output verification is reproducibility checking, not digital signing. Keep source CSV, two report files and exact version ZIP together in a private project folder for repeatability; back them up through ordinary local file copy. Reports include the complete data values so avoid private records or identifying information when sharing. The new study schema v1 is distinct from original TrendGuard v0.1 worksheet, which continues to work unchanged. There is no automatic migration of future study versions.

## Tests and provenance

Eleven tests pass, six unchanged native and five new. New tests run study and verify in separate processes, check exact sample values, all 49 integer reference lines and their omitted fits, invalid inputs, LF/CRLF quoted multiline numeric rejection and valid LF/CRLF records, undefined omission, no-overwrite and tampered report rejection. Rebuild exact ZIP using python package.py ../rebuilt.zip after checking the manifest. See FULL-PRODUCT-TESTS.txt and PROVENANCE.md.

Original MIT grant is retained unchanged for the original material, including NOTICE-LEGACY. New edition material uses LicenseRef-NULLIFY-Attribution-1.0 in LICENSE-SYNTHICSOFT-ATTRIBUTION; canonical text URL: https://github.com/mitty93-lang/NULLIFY/blob/15fde816d4314370b74ec3b3bab9c890cae1742f/LICENSE-SYNTHICSOFT-ATTRIBUTION. Preserve notices and attribution when distributing. To contribute, provide a reproducible non-identifying CSV fixture and a reference calculation without modifying the preserved original ZIP or tests.
