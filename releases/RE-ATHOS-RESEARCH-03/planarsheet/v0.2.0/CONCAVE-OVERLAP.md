# Exact concave-region overlap — ATHOS PlanarSheet
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

Compare two flat drawing regions, for example two notched craft-paper patterns.
The inputs are bounded simple polygons (3–48 vertices each), in a shared
coordinate unit, without holes. The existing exact triangular partition
divides each into disjoint interiors. Every cross-pair is clipped exactly
using rational arithmetic; the overlap pieces have disjoint interiors.
Summing their area moments and subtracting them once from the two original
regions gives the union moments. Reverse clipping independently checks the
intersection sums. No rounding or raster grid is used for the result.

    python -B planar_concave_overlap.py concave-overlap-example.json
    python -B -m unittest -v test_planar_concave_overlap test_planar_partition

Sample overlap 3 cm², centroid (5/2,1/2) cm; union 10 cm², centroid
(17/10,7/5) cm, ratio 3/10. Independent reference: 256 orthogonal
grid-cell cases, one fractional triangle, and malformed/mismatched inputs;
270 prior partition reference cases also passed. Boundary-only contact
has zero overlap area. Mathematical geometry only, no physical qualification.
Parent checkpoint SHA-256 d22b81fc49be3fb7215f562e0ba495cd2cd99a0524f2713e01b2d1ba694e29b1.
Private tested candidate; no independent release reviewer receipt.
