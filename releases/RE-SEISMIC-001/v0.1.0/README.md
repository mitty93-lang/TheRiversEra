# SeismicLedger v0.1.0

SeismicLedger helps geoscience labs and data custodians check that a tabular earthquake dataset and its map data describe the same events before releasing a teaching archive or analysis. It pairs two saved USGS ComCat exports by event ID and reports missing events, changed measurements, missing values, duplicate IDs and malformed exports. Each result includes SHA-256 fingerprints for both exact input files, so peers can repeat the check.

```sh
python -B seismicledger.py usgs-2024-01.csv usgs-2024-01.geojson --strict
python -B -m unittest discover -v
```

Download CSV and GeoJSON from the [USGS catalog API](https://earthquake.usgs.gov/fdsnws/event/1/) with the same filters. In the included example both downloads fetch global earthquakes of magnitude at least 6 from 2024-01-01 to the 2024-02-01 endpoint, with only the export format changed. The saved USGS deliveries contain 12 distinct event IDs, and all 96 checked fields align. Time fields compare exactly in epoch milliseconds; numerical CSV and GeoJSON fields compare as decimals, not rounded floats. Longitude, latitude and depth respect the documented [USGS coordinate order](https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson.php). A deliberate changed coordinate, absent magnitude and removed event each surface in the test report. Missing values never count as jointly measured values. An empty export produces a distinct status.

Use `--strict` for exit 0 on a nonempty aligned pair, 1 on differences or empty inputs, and 2 on invalid data. SeismicLedger audits export equivalence, not earthquake certainty, hazard or operational warnings. It performs no network requests and writes no files unless its stdout is redirected.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT source. Historical station-independent event metadata from the U.S. Geological Survey ComCat catalog; no agency endorsement.
