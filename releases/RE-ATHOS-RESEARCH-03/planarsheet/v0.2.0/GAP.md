# ATHOS exact convex planar separation
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
LicenseRef-NULLIFY-Attribution-1.0.

For two convex planar regions with rational vertices and common units,
compute the exact squared Euclidean distance and a pair of witness points.
Intersection uses existing clipping; touching or overlapping regions have
zero separation. Otherwise project each vertex onto every opposing segment
with the projection parameter clipped to [0,1], choosing a minimum.
The witness vector verifies that the respective extreme supporting
halfplanes contain all vertices. This certifies the convex gap even
when multiple nearest pairs exist.

    python -B planar_gap.py gap-example.json
    python -B -m unittest -v

Example: squared distance 2 cm², witness (1,1) and (2,2).
4,050 independent analytic rectangle distance cases; 28 total tests.
Exact spatial mathematics, not physical apparatus.
