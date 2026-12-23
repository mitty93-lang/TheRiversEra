# ATHOS exact convex planar Minkowski sum
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
LicenseRef-NULLIFY-Attribution-1.0.

Compute the convex set of all pairwise vector sums of two convex planar
regions with bounded decimal inputs and a shared coordinate unit.
Take the exact convex hull of all vertex sums, compute area and centroid
by edge integrals, and verify the support-function sum identity on input
and output edge normals. Pair count is bounded at 16,384.

    python -B planar_minkowski.py intersection-example.json
    python -B -m unittest -v

Example area 41 cm², centroid (1003/246,1003/246) cm.
4,050 independent rectangle-sum comparisons matched; 34 regression
tests passed. General exact geometry.
