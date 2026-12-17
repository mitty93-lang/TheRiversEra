# OrbitTieReserveHold v0.1.0

**A reserve can be restored on time without being sustainable.** In a synthetic two-site storage system, both sites restore one unit at the first healthy slot after a tie outage. At peak transfer rating one, the least storage cost is 5 whether only site A or only site B must also maintain its reserve at the next boundary. If both must maintain reserve, cost rises to 7. Supplying one local unit at B during the vulnerable hold period erases that joint price premium. With no tie transfers, holding A raises cost from 8 to 10, while holding B alone does not.

## Model and reproduction

Rows are `[mandatory_A, available_generation_A, mandatory_B, available_generation_B, healthy_tie]` in integral energy units per equal-duration slot. Menus list each site's `[capacity,cost]`. A declared contingency has one contiguous tie outage; no outage is also tested. Each site has a reserve floor, a healthy-slot grace period and a chosen hold duration in completed slots. Floor checks begin after the grace-th healthy slot and continue on every covered end-of-slot boundary. Longer holds cannot improve the attainable frontier because they add constraints. Floors do not waive mandatory demand. Starting inventory is common to all calendars, ending inventory equals it, and actions observe only current and prior rows. Free curtailment, lossless storage and no intra-slot reserve floor are explicitly modeled.

```sh
python -I -B tie_reserve_hold.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

The solver computes winning inventory states backwards over the observable-history tree. A state wins when one feasible current action obeys reserve floors and reaches a successor inventory that wins for every possible next observation. Independent verification advances a healthy-slot counter and enumerates generation use and signed transfers forwards. It checks 144 frontiers across 576 menu entries, plus the worked contrast and a matched extra-generation control.

PriorityRecovery varies the first required reserve boundary. This study fixes that deadline and varies sustained reserve occupancy while serving mandatory load. The results are a bounded, exact design comparison on a controlled fixture, not a measured orbital system or an operational recommendation.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
