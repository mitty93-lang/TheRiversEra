# ATHOS exact convex enclosure discrepancy
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

Given a flat drawing pattern, including interior holes, construct its
exact convex enclosing polygon using the outer vertices. Subtract the
original region's rational area and raw moments from the enclosure to
obtain the area, centroid and moments of the missing region. No raster
approximation is used. The separate boundary interval uses certified
rational square-root brackets for hull edges.

    python -B planar_hull_gap.py hull-gap-example.json
    python -B -m unittest -v test_planar_hull_gap test_planar_perimeter

Sample frame: enclosing square area 36 cm², original 32 cm², discrepancy
4 cm², fill ratio 8/9. 225 independent frame comparisons and previous
perimeter reference tests passed (six focused tests). A concave notch
and zero-gap convex controls also passed. Mathematical drawing geometry.
Private candidate; parent SHA-256
e086af62c355dc3cc7a64d70e07689efb9c0e5ad11571883287a89bda3554fed.
