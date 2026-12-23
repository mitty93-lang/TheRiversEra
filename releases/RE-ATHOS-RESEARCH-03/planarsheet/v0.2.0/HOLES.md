# ATHOS PlanarSheet regions with holes
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

Calculate exact area, centroid and second area moments for a simple
outer polygon with disjoint strictly interior simple polygon holes.
Run:

    python -B planar_holes.py holes-example.json
    python -B -m unittest -v

The worksheet contains a coordinate unit, outer boundary and zero or
more hole boundaries. Coordinates are bounded decimal strings. The
tool validates each boundary and rejects touching, crossing, exterior
and nested holes. Signed geometric integrals are normalized by ring
orientation; subtract each hole's area and raw moments before computing
the combined centroid and central moments. The example has area 72 cm²,
centroid (91/18, 73/18) cm, and central x²,y²,xy integrals
(5506/9, 3634/9, -290/9) cm⁴. 450 independent rectangle subtraction
comparisons and 12 regression tests pass. Pure planar geometry only.
