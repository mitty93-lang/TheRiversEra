# OvernightStops v0.1.0

Check saved transit stop times without accidentally moving after-midnight trips backward. OvernightStops converts service-day offsets into seconds, orders stops by their declared sequence and flags missing times, departures before arrivals and time reversals. It never changes the source feed.

Run `python3 -I -B overnightstops.py EXAMPLE.csv`. Requires GTFS stop_times columns trip_id, stop_sequence, arrival_time and departure_time. Exit 0 indicates no findings, 1 returns review items, and 2 rejects malformed input without JSON. Missing times may be legitimate in GTFS and are reported for review, not declared invalid. This tool does not infer time zones, dates, service activation, stop order outside each trip, or live vehicle status.

The [GTFS Schedule Reference](https://gtfs.org/documentation/schedule/reference/#stop_timestxt) documents 14:30:00 and 25:35:00. Their expected service-day offsets are 52,200 and 92,100 seconds. The supplied illustrative feed embeds these published values; it is not live transit data. An independent timedelta oracle checks 432 times, including values beyond midnight.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
