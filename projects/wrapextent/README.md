# WrapExtent v0.1.0

Check 2D GeoJSON point extents without treating observations across the dateline as nearly a full globe apart. WrapExtent finds the smallest longitude arc containing the points, flags ties, and checks whether the declared bounding box actually contains all observations. It is an offline archive QA tool for GIS educators and data stewards.

Python 3.10+: `python -B wrapextent.py fiji-example.json`. Accepts Points, MultiPoints, and Feature or FeatureCollection wrappers with 2D longitude/latitude. Unsupported polygons and 3D coordinates fail explicitly; project to 2D first. Bounding boxes describe point extents only, not the shape of intervening areas. JSON reports input hash, degrees, computed and declared extent, and coverage.

[RFC 7946 §5.2](https://datatracker.ietf.org/doc/html/rfc7946#section-5.2) gives the Fiji example [177, −20, −178, −16], spanning 5° rather than the 355° complement. The fixture models the published corner coordinates; it is not a set of measured sites. The independent circular enumeration test checks 220 combinations. The second fixture projects the longitude/latitude of a genuine historical [USGS catalog observation](https://earthquake.usgs.gov/fdsnws/event/1/) near the dateline; the exact original JSON source SHA-256 is `a25935f2f3248ffc88b976efa547f7805158548fe0eff7a12ff40b2e1d9b52a7`. The preserved source and 2D projection are packaged. This tool does not locate new events, navigate, or predict hazards.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Credit: IETF and USGS for reference material. See LICENSE and NOTICE.
