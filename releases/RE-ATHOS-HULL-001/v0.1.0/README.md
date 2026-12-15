# HullWitness v0.1.0

Find the smallest convex outline that encloses a saved set of planar points. HullWitness returns the extreme points in counterclockwise order, removes duplicate and intermediate collinear points, and computes the outline area exactly. A line or point is returned explicitly when no polygon exists.

Run `python3 -I -B hullwitness.py EXAMPLE.json`. Provide 1–10,000 planar [x,y] pairs using integer or quoted rational coordinates. Invalid input exits 2 without JSON. Project coordinates before using this on geographic data; this application does not process coordinate systems or reconstruct a concave boundary.

The [CGAL manual on 2D convex hulls](https://doc.cgal.org/5.2.1/Convex_hull_2/index.html) describes the Graham–Andrew scan. This implementation sorts coordinates and extends each half of the outline while removing non-left turns. The authored square has four extremes and exact area 4. The independent oracle enumerates every supporting line and its extreme endpoints in 150 deterministic point sets.

ATHOS public mathematical research, 2026-12-15 09:10:07 UTC. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
