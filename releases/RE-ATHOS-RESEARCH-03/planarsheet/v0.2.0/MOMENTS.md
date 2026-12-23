# ATHOS PlanarSheet area moments
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

Extend the exact polygon area/centroid worksheet to second moments of
uniform planar area, expressed as rational numbers. Run:

    python -B planar_moments.py example.json
    python -B -m unittest -v

The three entries represent the integrals of x², y² and xy over area.
Central moments use coordinates shifted by the centroid; dividing by area
gives the normalized covariance matrix. Raw and central moment units are
coordinate units to the fourth power; covariance entries are squared units.
For the included L-shape the area is 6 and central moments are 17/2, 4, -3.
The signed boundary formulas are orientation invariant after normalization.
Nine tests pass, including 270 independent rectangle-union cases and a
triangle control; self-intersecting polygons are rejected by the original
validator. This is planar mathematics, not a physical mass or inertia claim.
