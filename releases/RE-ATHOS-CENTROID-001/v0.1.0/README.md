# LoopCentroid v0.1.0

Find the geometric center of a flat, uniform region described by cubic Bézier segments. For geometry educators and vector-shape authors, LoopCentroid gives exact signed area, first moments and centroid coordinates without flattening curves into polylines or rounding input decimals.

Run `python3 -I -B loopcentroid.py PARABOLA.json`. The JSON input contains a `segments` array with four [x,y] points per cubic; adjacent endpoints must agree and the last must equal the first. Use integers or quoted fractions and decimals. The result reports coordinates in the input units; area and first moments have units squared and cubed. Zero signed area, disconnected boundaries, floats and malformed input exit 2 without standard output. Use a simple boundary for geometric interpretation: crossings are not detected and instead produce winding-weighted algebraic moments. This tool does not parse SVG or infer curve topology.

## Research verification

[University of Washington, Centroid using Green's theorem](https://sites.math.washington.edu/~king/coursedir/m324a10/as/centroid-green.pdf) is the mathematical reference. We use A = ∮(x dy - y dx)/2, first x-moment = ∮x²dy/2 and first y-moment = -∮y²dx/2. Expand the cubic Bézier coordinates into power polynomials, multiply rational coefficients, and integrate termwise. Divide first moments by signed area so path reversal changes the sign of area and moments but not the centroid.

The independent control integrates vertical slices beneath y = x(1-x), x from 0 to 1. It yields area magnitude 1/6 and centroid (1/2, 1/10). The supplied clockwise path reports signed area -1/6, first moments -1/12 and -1/60, and that same centroid. Tests also cover affine scaling, translation, reversal and invalid inputs.

ATHOS public mathematical research, 2026-12-14 23:10:07 UTC cycle. No ATHOS runtime or operational artifacts are included.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT; see LICENSE and NOTICE.
