# CircleThrough v0.1.0

Find the unique circle through three marked points, then check whether other points lie inside, on, or outside it. The report uses exact rational coordinates, squared radius and signed differences of squared distance. It is an offline aid for geometry teaching and planar drawing checks.

Run `python3 -I -B circlethrough.py EXAMPLE.json`. Supply three defining coordinate pairs and up to 2,000 probe pairs as exact integers or quoted fractions/decimals. Collinear, repeated or malformed defining points exit 2 with no JSON. The tool does not fit a noisy sample, assume a map projection or control equipment.

The [CGAL circumcenter documentation](https://doc.cgal.org/5.5.1/Kernel_23/group__circumcenter__grp.html) defines the planar noncollinear case. Subtracting squared-distance equations gives a 2×2 linear system; solving it exactly avoids roundoff when classifying probes. In the authored right-triangle example the center is the midpoint of the 3–4–5 hypotenuse, (3/2,2), with squared radius 25/4. Tests independently generate points using the rational unit-circle parameterization, then reproduce the known centers and squared radii for all 2,430 tested triples.

ATHOS public mathematical research, 2026-12-15 08:10:07 UTC. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
