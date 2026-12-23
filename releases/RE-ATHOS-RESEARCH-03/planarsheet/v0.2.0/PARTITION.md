# ATHOS exact simple-polygon triangular partition
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
LicenseRef-NULLIFY-Attribution-1.0.

Partition a simple planar polygon (including concave outlines) into
positive-area triangles through exact ear removal. Normalize winding,
remove redundant collinear boundary vertices, reject self-crossing
input, and choose only ears without another vertex in the triangle.
Verify all raw moments against the original polygon and check every
triangle pair for zero overlapping area. This is an area partition;
collinear removal may leave T-junctions rather than a conforming mesh.
Workload bounded to 96 original vertices.

    python -B planar_partition.py partition-example.json
    python -B -m unittest -v test_planar_partition test_planar_moments test_planar

Example notched polygon area 8 cm², centroid (2,5/4) cm.
270 independent orthogonal partition moment cases; 12 tests passed.
Exact geometry only.
