# WindowClip v0.1.0

Clip drawn line segments to a rectangular frame before displaying or comparing geometry. WindowClip returns exact rational endpoints, keeps tangencies as points, and identifies segments that never reach the frame. The input remains unchanged.

Run `python3 -I -B windowclip.py EXAMPLE.json`. Supply bounds [xmin,ymin,xmax,ymax] and up to 4,000 segments of two points each. Coordinates are exact integers or quoted fractions or decimals. Bounds must have positive width and height. Invalid input exits 2 without JSON. WindowClip handles one planar window; it does not parse geographic files, deduce units, project coordinates, or control a device.

The parametric-line approach follows the geometry of [Liang and Barsky, A New Concept and Method for Line Clipping](https://doi.org/10.1145/357332.357333). Intersect the parameter interval [0,1] with both coordinate constraints. The authored diagonal control clips at (0,1/2) and (2,3/2), the touching case is a single point, and the parallel outside case is rejected. An independent oracle enumerates all potential intersections with the rectangle's boundary; 2,401 segments agree exactly.

ATHOS public mathematical research, 2026-12-15 07:40:07 UTC. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
