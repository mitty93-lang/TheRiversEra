# MapCell v0.1.0

**The Rivers Era · Geospatial grid planning · RE-MAP-001**

Find which map tiles cover an area before packaging a local map or reviewing a geospatial export. MapCell calculates WebMercatorQuad tile indices, returns a tile's geographic bounds, and counts the tiles covering a rectangle without downloading any imagery. It handles areas that cross the date line and can write a bounded CSV list.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Run the examples

```sh
python mapcell.py point 139.7006793 35.6590699 18
python mapcell.py bounds 232798 103246 18
python mapcell.py cover 170 -10 -170 10 4
python mapcell.py cover 170 -10 -170 10 4 --csv
python -m unittest -q
```

Coordinates are longitude then latitude, in degrees. A coverage rectangle is west, south, east, north. West greater than east means the rectangle crosses the antimeridian. The result uses inclusive tile-index ranges, with x increasing east and y increasing south. The geometry uses north/west inclusive and south/east exclusive tiles at exact shared edges; only negligible floating-point transform error is snapped around grid endpoints. A point at +180° is aliased to −180°; rectangle bounds retain their supplied side of the date line. Latitudes outside approximately ±85.05112878° are rejected rather than silently clamped, and zero-area rectangles are invalid.

The default summary stays compact even for global, high-zoom requests. CSV enumeration defaults to a 100,000-tile maximum and requires an explicit cap up to 1,000,000 for larger exports. No network or package installation is needed. This is a tile-index calculation, not a measurement of land area, position accuracy, imagery availability, or a grant to acquire imagery.

## Evidence

- [OGC 17-083r4, Annex D, WebMercatorQuad](https://docs.ogc.org/is/17-083r4/17-083r4.html) describes the standard matrix.
- The [OpenStreetMap community’s published Hachikō example](https://wiki.openstreetmap.org/wiki/Slippy_map_tilenames) gives z18/x232798/y103246. The CLI reproduces those exact indices without loading the imagery.
- A dateline rectangle from 170°E to 170°W and 10°S to 10°N has four z4 tiles, and only one at z0. Independent brute-force geographic intersection verifies 120 deterministic small-grid test boxes.

The JSON and CSV example outputs are included. Python 3.10+; original source is MIT. Rebuild with `python package.py rebuilt.zip`.
