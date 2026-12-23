# ATHOS exact convex polygon union moments
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
LicenseRef-NULLIFY-Attribution-1.0.

Compute geometric moments of the union of two simple convex polygons
in a shared coordinate unit. Exact rational clipping finds their overlap.
Apply inclusion-exclusion separately to area, first moments and all three
raw second moments; centralize only after the union centroid is known.
Disjoint, touching, identical and overlapping inputs are supported.
Inputs use the preceding intersection worksheet schema.

    python -B planar_union.py intersection-example.json
    python -B -m unittest -v

Example: area 15, overlap 2, union centroid (179/90,179/90).
Raw moments: (235/3,235/3,739/12).
Central moments: (10259/540,10259/540,607/270).
4,050 independent rectangle union comparisons matched analytic integrals;
25 total regression tests passed. Pure geometric area integration, no
physical material or equipment qualification.
