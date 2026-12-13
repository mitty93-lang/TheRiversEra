# ChannelGauge v0.1.0

**The Rivers Era · Civil hydraulics · Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC**

ChannelGauge is a dependency-free worksheet for testing how a long, uniform, open channel carries flow. It accepts rectangular, triangular, and asymmetric trapezoidal cross-sections. Enter water depth to calculate discharge, or enter discharge to solve for normal depth. The worksheet also reports velocity, Froude number, critical depth and an optional comparison against a stated bank-lip depth.

## Quick start

```sh
python channelgauge.py --bottom 1.5 --left 2 --right 2 --slope .002 --roughness .013 --flow 3 --bankfull 1
python -m unittest -q
```

Python 3.10+. The calculation returns **0.603991 m** normal depth and **1.834193 m/s** mean velocity for 3 m³/s. The published [FHWA HDS-4, example 4.2 (SI), pp. 4-8 and 4-9](https://highways.dot.gov/media/211461#page=65) trial calculation rounds depth to **0.60 m**, with **1.85 m/s** velocity. It reports **2.96 m³/s** at the 0.60 m trial. ChannelGauge checks both reference trial depths (0.60 m and 0.70 m), the solved depth and velocity, and the preceding example 4.1 (1.371 m/s vs the handbook’s 1.36 m/s with rounded intermediates). These are handbook calculations, not field observations. The optional 1 m bank lip is separate from the FHWA example and is only an illustration. [Reference JSON](EXAMPLE-RESULT.json).

## Units and method

Width and depth are meters, slope is m/m (0.002 = 0.2%), side slopes are horizontal per unit vertical, and discharge is m³/s. For width at base b, depth y, and side slopes z₁ and z₂:

- Flow area: A = y × (b + ½(z₁ + z₂)y).
- Wetted perimeter: b + y × (√(1 + z₁²) + √(1 + z₂²)); hydraulic radius R = A divided by that perimeter.
- Discharge: A × R^(2/3) × √(bed slope) / Manning n. Approximate uniform flow treats bed slope as energy slope.
- The solver brackets the monotone flow function, then bisects it. Critical depth instead solves Q²/g = A³/top width for the same flow. A dry section has no Froude number. Critical depth is also null below the solver's discharge floor or outside its 1,000 m depth domain.
- Optional bank-lip output is a mathematical comparison, not a recommended freeboard. A negative distance indicates the given idealized depth is above the chosen depth.

Use `--depth` instead of `--flow` for a discharge check. Left and right default to zero, making vertical walls. There is no extrapolation beyond the solver's documented numerical domain. Failed input exits 2 without JSON.

## Limits

This is an idealized steady, uniform-flow calculation with a single roughness coefficient. It excludes runoff generation, flood routing, backwater, transitions, obstruction, scour and overtopping effects. It does not establish field capacity, regulatory compliance, required freeboard or suitability for construction. Use site observations and an appropriate engineering review for those decisions.

Source and original examples are MIT. Rebuild the package with `python package.py ../ChannelGauge-v0.1.0.zip`.
