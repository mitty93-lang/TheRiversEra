# ContourLoft v0.1.0

**The Rivers Era · Surveying and water resources · RE-SURVEY-001**

Estimate how much storage is added between surveyed water levels. Give ContourLoft a table of elevations and surface areas. It lets you compare two interpolation methods, look up area and volume at an intermediate stage, and solve backward for the stage at a requested relative volume. Use it to compare sparse survey tables or teach how assumptions affect the result.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Run the worked example

```sh
python contourloft.py memphis-usgs.csv --units us --stage 717 --volume 150
python -m unittest -q
```

Input columns are `stage,area`, with optional `reference_volume`. Use `--units si` for m, m² and m³ or `--units us` for feet, acres and acre-feet. Include strictly rising stage and nondecreasing area on a common vertical datum. You can repeat stage and relative-volume queries. Measured range only, no extrapolation. An inverse query on a flat interval reports both ends.

The model calculates volume above the first supplied stage. If authoritative published storage is supplied, the first published capacity is also subtracted before comparing. Slices use either linearly interpolated area (average end area) or linearly interpolated square root of area (conic). These are assumptions between observed elevations, not recovered bathymetry or an operational capacity determination.

## Benchmark

The 2021 Memphis Reservoir plate in [USGS Scientific Investigations Report 2023–5108, DOI 10.3133/sir20235108](https://doi.org/10.3133/sir20235108) gives seven example stages from 708.0 to 718.1 ft NAVD 88. The [direct source plate, table 1](https://pubs.usgs.gov/sir/2023/5108/downloads/sir20235108_plate07.pdf#page=1) gives 202.72 acre-ft of relative storage when subtracting its displayed endpoint capacities. From the sparse displayed areas the model computes 200.492 acre-ft conic and 203.045 acre-ft end-area. These approximate results differ from the published raster-based values and rounded source data; their difference is not a general model-accuracy bound.

The [USACE HEC-HMS technical reference](https://www.hec.usace.army.mil/confluence/hmsdocs/hmstrm/reservoir-modeling/reservoir-modeling-concepts-and-equations) describes the conic storage method. Independent tests check exact cone and prism volumes, partial slices against numerical integration, inverse round trips, hard input errors, and the real-data CLI. Rebuild via `python package.py rebuilt.zip`. Python 3.10+; original code is MIT and benchmark numeric data are credited to USGS.
