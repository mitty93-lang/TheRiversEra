# FlexEigen v0.1.0

## About

FlexEigen estimates the natural frequencies, mode shapes and static deflection of a uniform cantilever. Lab instructors and civil engineering students can compare two cross-sections, test unit conversions, or check a classroom measurement against an idealized reference. It performs calculations on supplied values only and does not control equipment.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Original MIT-licensed source. Python 3.10+ with no additional packages.

## Quick start

```sh
python flexeigen.py example.json
python -m unittest -v
```

The worked 500 mm rectangular beam with illustrative properties yields **26.1320 Hz** for its first bending mode and **0.7784 mm** static tip displacement for the specified end force and distributed load. These are calculated values, not measurements.

## Inputs and outputs

Use `m` or `mm` consistently for geometry; provide Young's modulus in GPa, mass density in kg/m³, free-end force in N, and uniform load in N/m. A rectangular section bends about the axis corresponding to its declared height. A tube supports an inner diameter from zero to strictly below the outside diameter. Request one to six modes and supply distinct sample positions as fractions of length (zero for fixed end, one for free end). The report includes cross-section area and moment, mass, frequencies in Hz, normalized modal shapes, deformations in meters and input SHA-256. An invalid scenario exits 2.

## Method and evidence

The Euler–Bernoulli fixed-free characteristic equation is `cos(beta) cosh(beta) = -1`. The standard-library solver brackets each root, then uses `f = beta² sqrt(EI/(rho A)) / (2 pi L²)`. The normalized modal shape is divided by its free-end value; signs follow that choice. Tip deflection is `F L³/(3 EI) + q L⁴/(8 EI)` for the declared end force and uniform load. The independent verification numerically integrates bending moment against a unit-load moment arm, tests eigenvalue residuals and scaling, and compares the first two roots to the values reported for a uniform cantilever in [NASA NTRS report 19970011190](https://ntrs.nasa.gov/api/citations/19970011190/downloads/19970011190.pdf#page=22).

The model assumes a uniform, linear elastic, slender beam with an ideal rigid clamp and negligible shear deformation. Diagnostics identify low slenderness and large individual deflection components; the thresholds are modeling prompts, not certification. The calculation does not specify loading limits or account for support compliance, damping, vibration forcing, added mass, buckling, fatigue or material failure.

Checksums: `sha256sum -c SHA256SUMS`. Rebuild with `python package.py rebuilt.zip`.
