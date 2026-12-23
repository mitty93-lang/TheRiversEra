# ATHOS PlanarSheet Workbook v0.2.0

Find the area and balance point of a flat polygon with uniform density. Useful for checking drawing worksheets or simple floor-plan geometry without software that rounds the coordinates. The report includes the polygon's orientation and exact rational area and centroid.

```sh
python planar.py example.json
python -m unittest -q
```

Python 3.10+, no dependencies. Supply a unit label and 3–256 ordered [x,y] pairs as bounded decimal strings. List the first vertex once; the tool closes the boundary. Concave shapes are supported. It rejects duplicate vertices, backtracking, intersections and boundary contacts. Coordinates are planar, not latitude/longitude. The basic area command accepts a single boundary; the region and workbook commands also handle holes. Area uses the square of the supplied coordinate unit. The centroid lies at the center of uniformly distributed area and need not be inside a concave boundary.

The sample L shape covers 6 cm² and has centroid (3/2, 1) cm. Tests reproduce the answer independently using two rectangles. Input data is limited to 64 KiB and is never executed. Invalid inputs return exit 2. Credit: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Exact mathematical worksheet software.

[Exact second area moments](MOMENTS.md) extends the original planar worksheet.

[Exact planar region moments with holes](HOLES.md) extends the simple polygon worksheet.

[Affine region moments](AFFINE.md) adds exact moment transformation to the region worksheet.

[Separated component moments](COMPONENTS.md) combines disconnected planar regions.

[Exact convex-region clipping](CLIP.md) adds rational half-plane intersections.

[Exact convex region intersection](INTERSECTION.md) adds area overlap and ratio.

[Exact concave-region overlap and union moments](CONCAVE-OVERLAP.md).

[Exact region overlap with holes](REGION-OVERLAP.md).

[Three-region coverage multiplicity moments](COVERAGE.md).

[Certified principal-spread intervals](SPREAD.md).

[Certified planar boundary length](PERIMETER.md).

[Exact convex enclosure discrepancy](HULL-GAP.md).

## Complete PlanarSheet workbook application

All eighteen exact planar operations now run in one data-only worksheet:
area/centroid, moments, holes, affine transformation, separated components,
clip, intersection, union, gap, Hausdorff discrepancy, Minkowski sum,
partition, concave overlap, region overlap, coverage counts, principal
spread, perimeter and convex enclosure discrepancy.

```
python -B planar_suite.py workbook-example.json
python -B planar_suite.py workbook-example.json --verify WORKBOOK-RESULT.json
python -B -m unittest -v
python -B package.py ../reproduced.zip
```

Each query uses a unique id, an explicit operation name and the corresponding
existing JSON input. Results preserve order, exact rational strings and
input SHA-256. Up to 32 queries and 64 KiB of input; invalid or duplicate
queries fail the entire workbook without partial output. No network or
optional dependencies. Inspect the bundled worksheet to see all 18 native
input formats. All individual commands and prior mathematical documentation
remain available. This toolkit provides plane-geometry mathematics and is
not a physical-device qualification.

Parent ZIP SHA-256 b9163187180d307dc43a73a7cedf91650d31d0d19c1dd1bb73d69deee116b418.
First-party credit Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
First-party v0.2.0 additions: LicenseRef-NULLIFY-Attribution-1.0, full text in LICENSE-SYNTHICSOFT-ATTRIBUTION. Attribution URL: https://github.com/mitty93-lang/NULLIFY. Prior public PlanarSheet v0.1.0 is preserved in [ATHOS research tranche 03](https://github.com/mitty93-lang/TheRiversEra/tree/main/releases/RE-ATHOS-RESEARCH-03/v0.1.0). This is its integrated workbook upgrade, not a separate catalogue product.

Historical MIT grant and notice for the original v0.1.0 files are retained in LICENSE-LEGACY-MIT and NOTICE-LEGACY.
