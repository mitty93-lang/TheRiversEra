# SpectraPin v0.1.0

## About

SpectraPin converts detector pixels into wavelengths from already matched spectral reference peaks. Educators, instrument maintainers and analysts can fit a linear or quadratic calibration, test it on separate reference lines, and convert new pixel readings only if that test passes. Software runs locally and never controls an instrument.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Licensed under MIT. Python 3.10+; no additional packages.

## Quick start

```sh
python spectrapin.py example.json
python -m unittest -v
```

With illustrative detector positions and seven real NIST neutral-neon wavelengths, the worked example holds two lines out and finds a **0.002761 nm** held-out RMS residual and **0.002836 nm** largest absolute residual. It accepts the requested **0.025 nm** limit and returns about **622.000902 nm** for pixel 1000. These are software-verification results on illustrative positions, not laboratory measurements or instrument accuracy claims.

## Inputs and checks

- Declare `medium` as `air` or `vacuum` consistently for all reference values. Use `unit` equal to `nm` or `angstrom`. Output wavelengths and residuals are always nm; 1 Å equals 0.1 nm. The code does not convert between media.
- Put the reference wavelengths in `references`, keyed by unique IDs. For each experimentally matched peak, supply its ID, continuous detector `pixel`, and positive `sigma_nm` as the relative weighting scale. Choose `set` equal to `fit` or `validate` before examining the result. Repeated line IDs and pixel positions are rejected.
- Choose degree 1 or 2 and a declared increasing or decreasing dispersion. Provide at least degree+2 fitted lines and two separate validation lines inside the fit interval. The fit uses weighted least squares on centered and scaled pixels with a twice-reorthogonalized QR solve. Both end derivatives must have the declared sign, sufficient for strict monotonicity at these degrees.
- The validation gate uses the maximum absolute held-out residual against `holdout_limit_nm`. When any line exceeds it, exit 1 reports the fit and validation diagnostics and withholds query predictions. Input unsupported or invalid, ambiguous fit, and queries outside the interval exit 2. Accepted cases exit 0.
- Use a noise and uncertainty model appropriate to your actual readings. The fit does not identify peaks, model uncertainty in the pixel axis, remove outliers automatically, account for line blending, or certify instrument calibration. The stated holdout threshold is not a measurement uncertainty.

## Reference and verification

[NIST Handbook of Basic Atomic Spectroscopic Data: Strong Lines of Neon](https://physics.nist.gov/PhysRefData/Handbook/Tables/neontable2.htm) provides the seven air-wavelength values used in the example. Example detector positions follow a known linear response with small, disclosed offsets in pixels: +0.010, −0.045, +0.030, +0.070, −0.025, +0.025, −0.025, in ascending wavelength. Two lines are reserved before the fit. `example-output.json` records the exact worked run.

Verification covers an independent closed-form weighted linear regression, exact quadratic calibration, declining and nonmonotonic dispersion, holdout separation, rejection behavior, and the actual CLI. Verify package content with `sha256sum -c SHA256SUMS`.

From this folder, rebuild the release archive with `python package.py ../SpectraPin-v0.1.0.zip`.
