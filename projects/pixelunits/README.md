# PixelUnits v0.1.0

Convert archived Landsat Collection 2 Level-2 surface-reflectance and surface-temperature digital-number samples into physical units for teaching and reproducible GIS data checks. Fill stays null instead of becoming a misleading negative reflectance or 149 K. The offline tool accepts a CSV with `sample,product,dn` and writes an input hash and per-record results. It checks 16-bit storage, not product-specific valid ranges, atmospheric quality, or cloud flags. It is not a georeferencing or image-acquisition tool.

Python 3.10+: `python -B pixelunits.py samples.csv`. The included reference projects two actual USGS worked example values: reflectance DN 18,639 → 0.3125725, and temperature DN 44,947 → 302.62974494 K. These agree with the rounded [USGS publication](https://www.usgs.gov/faqs/how-do-i-use-a-scale-factor-landsat-level-2-science-products?qt-news_science_products=0). Zero fill is documented in the [USGS Collection 2 guide](https://www.usgs.gov/landsat-missions/landsat-collection-2-level-2-science-products). Sample files contain no scene or location records. Run `python -B -m unittest -v` for independent integer arithmetic, fill, range and bad-input checks.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
