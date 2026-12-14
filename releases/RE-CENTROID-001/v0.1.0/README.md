# PolyMoment v0.1.0

Find the area and center of a uniformly filled flat outline from its ordered vertices. This worksheet rejects crossings and overlapping edges and reports exact rational results for classroom geometry and drawing checks. Coordinates are Cartesian and share one unit. The tool does not perform geodetic or structural calculations, and it does not support holes.

Use Python 3.10+ with a CSV headed x,y:

    python polymoment.py example.csv
    python -m unittest -v

The L outline has area 5 square units and centroid (11/10,11/10). The tests derive this separately by adding two rectangles and test 49 rectangles against their elementary area and midpoints.

[Paul Bourke's polygon geometry notes](https://www.paulbourke.net/geometry/polygonmesh/) give the signed area and area-centroid equations. The implementation uses exact rational edge orientation and moments.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
