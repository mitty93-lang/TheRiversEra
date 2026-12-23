# ATHOS PlanarSheet affine region moments
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

Transform the validated planar region (including disjoint interior holes)
with an invertible 2×2 decimal matrix M and translation t. The area
changes by |det M|, the centroid by M c + t, and the central second
moment matrix by |det M| M J Mᵀ. Raw moments follow by shifting the new
centroid. This avoids remeshing or rounding transformed coordinates.

    python -B planar_affine.py affine-example.json
    python -B -m unittest -v

The supplied map reflects and stretches the region; area becomes
144 cm² and the centroid becomes (103/6,-1/18) cm. The determinant
identity provides an internal exact check. 496 independent transformed
vertex worksheets matched all area and moment components, including
reflections, and all 14 tests pass. Singular maps are rejected.
Geometric area moments only; no physical mass or inertia claim.
