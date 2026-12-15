# BernsteinBounds v0.1.0

Find a mathematically guaranteed range for an exact polynomial on [0,1]. Use it to check a fitted curve before relying on its normalization, nonnegativity or upper limit. Checking sampled positions can miss excursions between them; this tool encloses both global extremes using exact rational arithmetic.

Run `python3 -I -B bernsteinbounds.py CENTERED.json --depth 1`. The JSON input contains ascending power coefficients (constant through degree 12) and a positive tolerance; supply integers or quoted exact rational fractions/decimals. Output encloses the minimum and maximum separately. Exit 0 means both enclosure widths meet the requested tolerance. Exit 1 returns valid but looser enclosures when the depth limit is reached. Exit 2 rejects invalid input without emitting JSON. The tool works only on the closed unit interval and cannot certify measurement or model quality.

## Method

The [Farouki and Goodman paper on the Bernstein basis](https://doi.org/10.1090/S0025-5718-96-00759-4) analyzes this basis. Each Bernstein basis function is nonnegative on [0,1], and the binomial theorem gives their sum as one. The curve is therefore bounded by the smallest and largest coefficients. If p(x)=Σ c_k x^k has degree bound n, coefficient i in Bernstein form is Σ_{k≤i} c_k C(i,k)/C(n,k). Midpoint subdivision uses the two diagonals of the triangle of exact coefficient averages. The endpoint values on each retained interval provide attainable inner bounds, while the convex-hull coefficient bounds give outer bounds. Only intervals that can widen either extremum beyond tolerance are split.

## Verification

The shipped polynomial (x−1/2)²+1/16 has minimum 1/16 and maximum 5/16 by direct evaluation of its stationary point and endpoints. The default fixture reaches exact singleton enclosures after one split. Independent analytic stationary-point checks tested both extrema for 343 small signed quadratics (686 enclosures); another case compared 258 exact samples of a degree-six polynomial with the certified bounds. The off-center test at depth zero yields a valid unresolved report instead of claiming the requested tolerance.

ATHOS public mathematical research, 2026-12-15 00:10:07 UTC cycle. No ATHOS runtime or operational artifacts are included.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT; see LICENSE and NOTICE.
