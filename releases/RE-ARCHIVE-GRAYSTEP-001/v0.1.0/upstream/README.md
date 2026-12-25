# GrayLedger v0.1.0

Inspect a grayscale research image without rendering or changing it. The command reports source sample depth and range, exact mean, endpoint counts, an equal-width 16-bin histogram and SHA-256 of the raster bytes. This helps check that an export preserved 16-bit measurements and that a data transfer retained the pixel payload.

    python -I -B grayledger.py EXAMPLE.pgm

Use Python 3.10+, no dependencies. The example is an original 3×2 chart with 16-bit big-endian samples, sample range 0–65,535 and mean 21,849/2. These statistics use stored code values; they are not photometric or gamma-linearized metrics. Bin j includes samples v satisfying j ≤ 16v/(maxval+1) < j+1. INVALID.pgm demonstrates rejection when a sample exceeds declared maxval, exit 2 without partial JSON.

The [Netpbm PGM format specification](https://netpbm.sourceforge.net/doc/pgm.html) defines the P5 header, one byte below maxval 256 and otherwise two big-endian bytes. This offline profile supports one P5 image, four million samples, and one separator byte after maxval. It rejects plain P2, concatenated images and trailing data, and handles comment lines before the final separator.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
