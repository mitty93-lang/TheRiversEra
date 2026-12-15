# RingDocket v0.1.0

Check saved two-dimensional GeoJSON polygon rings before exchanging map data. RingDocket reports each exterior or hole's closure and winding. Rings with a longitude jump of at least 180 degrees are held for manual antimeridian review rather than interpreted using planar winding.

Run `python3 -I -B ringdocket.py EXAMPLE.json`. Accepts one Polygon or MultiPolygon geometry without feature wrappers. Exit 0 means the supported checks passed; exit 1 returns ring findings; exit 2 rejects malformed or unsupported input without JSON. This is a winding and closure audit, not a topology validator, spherical area calculator or automatic repair.

[RFC 7946 §3.1.6 and Appendix A.3](https://www.rfc-editor.org/rfc/rfc7946.html#section-3.1.6) specify the rule and provide the two-ring example transcribed in the fixture: counterclockwise outer ring and clockwise hole. The program computes planar signed area exactly within its declared coordinate scope. An independent fixture generator checks both known directions for 202 rectangles across a range of positions.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT; the RFC coordinate example is separately attributed.
