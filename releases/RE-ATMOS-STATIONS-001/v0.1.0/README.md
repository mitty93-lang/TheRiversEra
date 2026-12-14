# SondeScope v0.1.0

Shortlist historical weather-balloon stations before downloading large sounding archives. SondeScope reads a saved NOAA IGRA fixed-width station inventory, selects stationary stations whose archive spans the requested years, and ranks candidates by great-circle distance from a site. Atmosphere researchers, science teachers and data stewards can reproduce the shortlist using its input hash.

```sh
python -B sondescope.py igra-midwest.txt 39.8 -89.65 2000 2020 --radius 450 --limit 5
python -B -m unittest -v
```

Requires Python 3.10+; no dependencies, API credentials or runtime online access. For global searches replace the fixture with the complete official inventory. Arguments are decimal latitude/longitude, inclusive first/last year, radius in kilometers and maximum candidates. JSON includes total identified stations, separately counted unidentified summary rows, mobile exclusions, fixed stations matching the date envelope, radius matches and sorted station data. IGRA period-of-record bounds do not establish continuous yearly coverage, and current inventory coordinates are not historical station tracks. Use the resulting IDs to check and retrieve the actual sounding series.

[NOAA archive](https://www.ncei.noaa.gov/products/weather-balloon/integrated-global-radiosonde-archive) · [Exact source endpoint](https://www.ncei.noaa.gov/pub/data/igra/igra2-station-list.txt) · [Schema](https://www.ncei.noaa.gov/pub/data/igra/igra2-list-format.txt)

The official US government station inventory captured for this run was 260,950 bytes; `GLOBAL-CHECK.json` retains its SHA-256 and full global benchmark. `igra-midwest.txt` consists of byte-identical Illinois, Missouri, Indiana, Iowa, Wisconsin, Kentucky, Michigan and Minnesota rows plus two official Unicode station rows, one mobile record and the unidentified summary record to reproduce parser edge cases. All three full-inventory Springfield query matches are present in the fixture. Lincoln, Illinois is nearest at 47.273814 km, confirmed independently through a Cartesian chord calculation. The full file returned 2,931 identified stations, 102 mobile records and one unidentified summary row. No measurements are simulated.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
