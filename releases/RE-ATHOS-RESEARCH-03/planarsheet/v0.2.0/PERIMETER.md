# ATHOS certified planar boundary length
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

Compute exact rational enclosing intervals for the outer and inner
boundaries of a planar drawing region. Each edge's squared length is
rational; integer square-root brackets bound the segment length. Sum
the brackets for the total, including hole boundaries. The dimensionless
area divided by squared total length is bounded using monotonicity.

    python -B planar_perimeter.py perimeter-example.json
    python -B -m unittest -v test_planar_perimeter test_planar_spread

The square frame sample has 24 cm outer boundary, 8 cm inner boundary,
32 cm combined length and area/length² = 1/32 exactly. 225 independent
rectangle/frame cases and 49 high-precision right-triangle cases passed,
along with the previous spread tests (seven focused tests total).
The specified precision is per edge; the total interval width grows at
most linearly in the number of edges. Mathematical drawing geometry only.
Private checkpoint; parent SHA-256
3d73d9faf5ff2bae452f3ace15822f2975ba23178fd248094b05681621927941.
