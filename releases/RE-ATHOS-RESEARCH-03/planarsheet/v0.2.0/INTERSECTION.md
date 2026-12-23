# ATHOS PlanarSheet convex region intersection
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

Compare two convex polygons in a shared planar coordinate unit.
Normalize boundary orientation, clip along the second polygon's
edges, and compute intersection area, union area, area ratio and
intersection centroid in exact rational arithmetic. Reverse the clip
direction as an internal area/centroid cross-check. Zero-area contact
has no area centroid.

    python -B planar_intersection.py intersection-example.json
    python -B -m unittest -v

The sample triangle and square intersect in area 2, union area 15,
area ratio 2/15, intersection centroid (5/3,5/3). 4,050 independent
rectangle pairs matched, and all 22 regression tests passed. Simple
convex polygons only; no physical interpretation or geographical
coordinate transformation.
