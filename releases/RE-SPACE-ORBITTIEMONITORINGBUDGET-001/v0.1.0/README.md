# OrbitTieMonitoringBudget v0.1.0

**Monitor only the outage slots that distinguish two possible histories for the first time.** This certifies the unique smallest set of outage-time monitoring opportunities that retains exactly the same information as always-on monitoring, for a listed contingency support. A reserve controller can then use the same decisions as under full monitoring without requiring the signal at any other outage time.

A scenario is `[outage_start, outage_length, low_efficiency_slot]` in discrete slots. A healthy nominal calendar is included. Tie availability is always observed; the current low-efficiency marker is automatically observed when the tie is up. The controller remembers all prior observations. An outage-time monitoring mask is fixed before execution and pays only for slots at which monitoring can be used while the tie is down. The worked six-slot example needs slots 0 and 2: each first separates a different pair of outage calendars. Slot 3 is unnecessary despite containing a possible low-efficiency event, because its only affected pair was already distinguished at slot 2.

For any two calendars, take the first slot when full observations differ. Prior observations are equal under every mask. If that first difference is available without paid monitoring, all masks preserve it. If both calendars are down when their markers first differ, that slot must be monitored; omitting it merges the pair at that time. Once the pair has split, perfect recall keeps it split. Taking the union of all required first-difference slots therefore preserves every full-information partition at every time, and omitting any selected slot necessarily changes one. The program includes one witness pair per selected slot. Complexity is quadratic in calendar count times the horizon length.

The independent reference explicitly reconstructs prefix partitions for every mask on 100 generated supports (2,480 comparisons). The guarantee preserves information for these declared calendars, including whatever reserve decisions use it; it does not assert that less monitoring could never suffice for a particular cost or that the calendars describe an actual grid.

```sh
python -I -B monitoring_budget.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
