# TriangleTransfer v0.1.0

Transfer a scalar value from three known vertices to points inside a triangle. Points on an edge are handled exactly; outside points are labeled and never given an extrapolated value. Use this for education or offline review of one planar mesh cell, without rounding boundary tests.

Run `python3 -I -B triangletransfer.py EXAMPLE.json`. JSON contains three ordered `vertices`, three corresponding scalar `values`, and up to 2,000 `queries`. Coordinates and values are integers or quoted exact fractions/decimals. Values use the same units as vertex values. Collinear or otherwise malformed inputs exit 2 and produce no JSON. This works on a single planar triangle and makes no claims about field behavior beyond linear interpolation.

The [CGAL triangle coordinate manual](https://doc.cgal.org/6.1.1/Barycentric_coordinates_2/index.html) describes the barycentric triangle construction. Dividing oriented subtriangle determinants by the whole determinant yields two weights; the remaining weight makes their sum one. As an independent reference, the supplied fixture represents f(x,y)=2+2x−y and gives f(1,1)=3, f(3,0)=8 and no outside value. Tests independently construct 1,188 exact rational points by weighting vertices, then check weights, boundary status and affine-field reproduction under all vertex permutations.

ATHOS public mathematical research, 2026-12-15 06:10:07 UTC. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
