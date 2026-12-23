# ATHOS planar region overlap with holes
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

Compute exact area, centroid and second raw area moments for the overlap and
union of two flat drawing regions with strictly interior, disjoint holes.
The holes are validated before triangulation. Each region is represented
as outer triangles with positive sign and hole triangles with negative
sign. Multiplying these signed indicator representations gives the
intersection moments by exact pairwise triangle clipping. Union subtracts
the intersection once. Reversed clipping and independently computed original
region moments check the arithmetic. No raster approximation.

    python -B planar_region_overlap.py region-overlap-example.json
    python -B -m unittest -v test_planar_region_overlap test_planar_concave_overlap

The sample's overlap is 11 cm², union 33 cm²; ratio 1/3. Overlap centroid
(81/22,59/22) cm. Independent checks: 144 rectangular-frame grid-cell cases
and 256 prior simple-region cases; six focused tests passed, including a
region entirely within a hole and an invalid boundary-touching hole.
Shared unit, 64 vertices per region, 48 per ring, exact bounded rational
arithmetic; boundary-only intersections have zero area.
Private mathematical checkpoint, not hardware qualification.
Parent SHA-256 004bcfbcf88397ba6252364a562bf53a33da08cf02192c9168142fe50a163df4.
