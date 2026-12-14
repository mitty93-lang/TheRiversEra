# DirectBound v0.1.0

DirectBound gives civic developers, transit researchers and riders an offline way to answer a concrete question: which scheduled rides connect these two physical stops without a transfer on this service date? It reads an agency's saved GTFS ZIP, applies calendar exceptions, checks stop order and boarding rules, and returns auditable departures and arrivals. It records which trips were dropped from a wheelchair-filtered result because the feed did not confirm accessibility.

```sh
python -B directbound.py ccrta-route95-subset.zip 0:1406 0:1111 2026-08-24 --require-trip
python -B -m unittest discover -v
```

Use physical stop IDs from `stops.txt`. Times are on the GTFS service day: `25:00:00` is 01:00 the following calendar day on the selected service date. The report includes agency timezone strings, preserves approximate timepoints, and does not substitute a later/earlier trip or treat missing access flags as yes. The `--after` and `--before` filters are inclusive on departure time. `--wheelchair` requires explicit accessibility for the vehicle and both stops, making the result conservative where parent-station or agency descriptions are absent. This direct-route core deliberately excludes frequency templates and conditional boarding/dropoff. It does not plan transfers, expand parent stations, predict delays, certify live accessibility or call a network service. `--require-trip` returns exit 1 for zero qualifying trips and still emits JSON for the audit.

The package includes a **modified, narrow fixture** extracted from the [Corpus Christi Regional Transportation Authority static feed](https://www.ccrta.org/knowledge/gtfs-feed), licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). It retains Route 95, the requested physical endpoints, their selected calling times, and the relevant exception-based service on August 24, 2026. Omitted routes and fields make it a test fixture, not a full rider feed. Independent direct reading of those stop-time rows identified eight rides, each 45 minutes, with departures from 07:45 to 22:20. Running the full 10,830,046-byte original archive returned the same eight rides for this pair/date. Its SHA-256 is `92935f9742c813bcebea5b85e637a2d4963143011641c86f6637e27f8056fdb3`; the included `reduce_ccrta.py` verifies that exact source before reducing it. An accessibility-only run returns none because the agency did not provide the required flags in this snapshot. The schedule is historical.

Method: [Official GTFS Schedule Reference](https://gtfs.org/documentation/schedule/reference/). Corpus Christi Regional Transportation Authority is the original data author; no endorsement is implied. Code under MIT. Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
