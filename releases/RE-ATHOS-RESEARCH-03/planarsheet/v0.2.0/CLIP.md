# ATHOS PlanarSheet exact convex-region clipping
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

Intersect a validated convex planar polygon with a list of half-planes
a x + b y <= c. Each edge intersection is computed exactly using
rational arithmetic; the output preserves rational coordinates,
area and centroid. Empty and boundary-only intersections have zero
area and no area centroid.

    python -B planar_clip.py clip-example.json
    python -B -m unittest -v

The example clips a square by two half-planes to a triangle with area
2 and centroid (5/3, 2/3). 4,050 independent rectangle calculations
verify area and centroid; triangle and boundary controls and all 19
tests pass. Coordinates are planar; this is mathematical worksheet
geometry, not physical modeling. Concave input is rejected.
