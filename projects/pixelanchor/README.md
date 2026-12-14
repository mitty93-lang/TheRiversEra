# PixelAnchor v0.1.0

Check where a raster will land on a map before handing it off. PixelAnchor reads the world-file sidecar, reports the outer footprint and distinguishes the first pixel center from the first outer corner. Use it for archive and GIS handover checks when a raster looks shifted half a pixel, or when a rotated raster footprint cannot be inferred from its upper-left coordinate alone.

Run `python3 -I -B pixelanchor.py GDAL-EXAMPLE.wld --width 3 --height 2 --probe 440750 3751290`. Supply the raster dimensions separately. Repeat `--probe X Y` to convert known map positions back to fractional pixel indices, counted from pixel centers. Exact rational strings avoid rounding. The polygon corners are returned in image order (upper left, upper right, lower right, lower left), while the bounding box is the coordinate extrema. Edge membership includes the exact outer edges. Invalid or singular sidecars exit 2 without JSON.

The input is the six-line ASCII world file only. This does not read or modify the raster, infer its coordinate reference system, reproject it, compare embedded metadata, produce a GeoJSON claim or certify surveyed coordinates.

## Benchmark and method

The numeric values in GDAL-EXAMPLE.wld are the six-coefficient [official GDAL WLD example](https://gdal.org/en/stable/drivers/raster/wld.html). The independent [GDAL geotransform convention](https://gdal.org/en/stable/tutorials/geotransforms_tut.html) specifies a pixel-corner origin at (0,0) with the upper-left pixel center at (0.5,0.5). Thus a 60 by -60 cell sidecar needs a -30,+30 origin change. For the demonstrative 3x2 dimensions supplied by this project, the resulting outer bounds are x 440720–440900 and y 3751200–3751320, derived without using the program. The tool also checked exact inverse coordinates for 169 independently constructed rotated/rational probes.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT; see LICENSE and NOTICE. The GDAL numerical example is attributed above.
