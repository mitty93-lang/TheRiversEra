# ATHOS exact filled convex polygon Hausdorff discrepancy
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
LicenseRef-NULLIFY-Attribution-1.0.

Quantify the maximum closest-point discrepancy between two filled convex
regions sharing a coordinate unit. For each direction, distance to the
opposing closed convex region is convex; its maximum on a polygon occurs
at a vertex. Exact vertex projections onto opposing segments find nearest
points, with zero when inside. The projection support condition verifies
the nearest target point. Report both directed squared discrepancies and
their maximum, together with witnesses. This differs from minimum separation
and reports mismatched extents even when regions overlap.

    python -B planar_hausdorff.py intersection-example.json
    python -B -m unittest -v

Example directional squared distances: 2 and 8 cm²; symmetric 8 cm².
4,050 independent analytic rectangle comparisons; 31 tests passed.
Geometry only, not apparatus design.
