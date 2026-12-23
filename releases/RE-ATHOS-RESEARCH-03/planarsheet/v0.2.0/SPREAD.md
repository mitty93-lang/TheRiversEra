# ATHOS certified planar principal-spread intervals
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

For a uniformly weighted flat drawing region with interior holes, compute
the exact centered covariance from the existing rational area moments.
The two eigenvalues describe principal variance of area distribution.
Their square-root discriminant is bounded using integer square root at
an explicit decimal precision, yielding certified rational intervals;
isotropic shapes have equal values. This is mathematical shape analysis,
not a physical inertia or material property calculation.

    python -B planar_spread.py spread-example.json
    python -B -m unittest -v test_planar_spread test_planar_holes

Centered square frame sample has area 32 cm², centroid (3,3) cm, both
principal variances 10/3 cm² exactly. 160 independent rectangle/rotation
checks, 341 rational square-root brackets, an asymmetric-hole high-precision
reference and 450 previous rectangle-hole checks passed in seven tests.
Private checkpoint; parent SHA-256
604ec69f01d01fe3f999fda1547d40db6d29902ccd074f3ecb34ea60a507dda0.
