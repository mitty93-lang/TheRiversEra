# DriftGate

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## About

DriftGate estimates how far an instrument clock was from a trusted reference and how fast that difference changed. It reads archived, already paired local and reference timestamps from CSV. Use it to assess time-alignment quality before merging measurement files or to compare separate calibration sessions. It processes data offline and does not contact a time server or change a clock.

## Quick start (Python 3.10+)

```sh
python driftgate.py fixtures/calibration.csv > result.json
python -m unittest discover -v
```

The included example produces a qualified estimate near +23 ppm for one segment and −140 ppm for another. The third segment's injected +1,800 ppm exceeds the default 1,000 ppm limit. Positive drift means the reference-minus-local offset grows as local seconds advance; this is a correction rate, not necessarily the sign used by an instrument vendor. With `--require-qualified`, a valid report containing a review segment exits 3. Malformed input exits 2.

## Input and output

Use the exact CSV header `segment,observation_id,local_seconds,reference_seconds,uncertainty_seconds`. Provide equal-unit clock readings for a single paired observation on each row. The uncertainty column is a nonnegative uncertainty bound in seconds, not a correction. Use one segment per uninterrupted calibration interval and a shared time basis; split known clock-reset or discontinuity points before fitting. Local timestamps must be distinct and have at least a one-second span. Segment and row labels use simple identifiers. Input is capped at 12 MiB, 30,000 observations and 500 segments.

JSON gives each segment's local origin, fitted offset at origin in seconds, drift in parts per million, fit residual RMS, observed span, and per-observation residuals and review gates. Mapping within the observed interval follows `reference ≈ local + offset_at_origin + drift_ppm / 1e6 × (local − origin)`. IDs and provenance hashes are included rather than assuming rows correspond to an active platform or a certified reference.

## Method and testing

Input is parsed as decimal and differences formed before conversion to floating point, avoiding cancellation of fine clock offsets at large epochs. A bounded, time-stratified median-of-pairwise slopes sets a robust pilot. A median absolute deviation threshold screens it, with explicit minimum residual and per-observation uncertainty floors; a centered least-squares refit then estimates the final line. Review gates include outlier share, drift magnitude, and post-refit error. Segment review prevents an unconditional pass when there are too few usable points or a duplicate timestamp. Tolerance controls are `--min-gate-seconds`, `--maximum-absolute-ppm` and `--maximum-outlier-fraction`. Defaults are demonstration values; derive operational thresholds from instrument and reference specifications. The estimator does not align unpaired samples or establish traceability, and an affine model cannot explain missed timestamps, nonlinearity, or a clock step.

[Fixture provenance and rationale](PROVENANCE.md) · [v0.1.0 release](RELEASE-v0.1.0.md) · [MIT license](LICENSE).

From this folder, rebuild the release archive with `python package.py ../DriftGate-v0.1.0.zip`.
