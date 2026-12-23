# ATHOS PlanarSheet separated component moments
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

Combine exact area, centroid and second area moments from multiple
separated polygon components, each with its own disjoint interior
holes. The worksheet requires noncontacting, nonnested outer boundaries;
an island within another component's hole is outside this input scope.
Internal boundaries use the existing exact validation.

    python -B planar_components.py components-example.json
    python -B -m unittest -v

Add area, first moments and raw second moments of each component;
compute central moments only after combining centroids. The example
has component areas 72 and 6, combined area 78 and centroid
(17/3,301/78). 225 independent rectangle-plus-hole cases and all
16 regression tests pass. This is exact geometry, not physical mass.
