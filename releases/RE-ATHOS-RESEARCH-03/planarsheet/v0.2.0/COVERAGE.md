# ATHOS exact three-region coverage
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

Compare three flat drawing patterns with possible interior holes. The
worksheet returns exact area, centroid and second raw area moments covered
by exactly one, two or three patterns, along with their union. This uses
the previous signed triangular region partition and rational clipping.
For each moment, let S1 be the sum over all single regions, S2 the sum
over all pairwise intersections, and T the triple intersection. Then
exactly-one = S1−2S2+3T; exactly-two = S2−3T; exactly-three = T.
Reversing triple clipping checks consistency; weighted multiplicity
moments must recover the sum of individual region moments.

    python -B planar_coverage.py coverage-example.json
    python -B -m unittest -v test_planar_coverage test_planar_region_overlap

Sample exactly-one/two/three areas 9, 9, 6 cm²; union 24 cm². 81 independent
triple-frame grid-cell cases and 144 preceding two-frame controls passed.
Six focused tests. Shared units, maximum 24 vertices per region, simple
outer ring and disjoint interior holes. Mathematical geometry only.
Private checkpoint; parent SHA-256
e4224b4990d487abae14149736c04a7feb2f129f0605ea315e45946a4f82b40e.
