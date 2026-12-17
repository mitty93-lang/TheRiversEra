# OrbitTieReserveConfirmation v0.1.0

**Knowing the reserve-date rule can replace reverse transfer, even when every energy and outage trajectory is unchanged.** In this synthetic fixture, the confirmed lag pair says which site counts its reserve deadline one healthy slot later. At storage cost 5, an undisclosed lag requires ratings one in both directions. Revealing the lag pair before actions start makes forward rating one sufficient at the same price. If reverse transfer is unavailable, the undisclosed case needs storage cost 7 instead of 5.

Two sites have lossless integral storage and separate directional transfer bounds. A contingency declares one common onset with potentially unequal directional loss durations. Each site's recovery clock starts at its incoming direction's recovery. An abstract contract lag offsets the reserve window, not the physical restoration or observations. Possible pairs of lag values are fixed ahead of time; the controller either sees the realized pair before the first action or never sees it. Recovery promises never rely on the direction's failure being confirmed by a sensor: actual availability is observed in both cases. Both designs must serve the same mandatory demand and restore their common initial inventory, with free curtailment and no loss. A healthy trajectory has no extra recovery promise.

```sh
python -I -B tie_reserve_confirmation.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Every physical history and any disclosed lag determine the class of scenarios requiring a common action. At a given boundary, that shared action must meet each candidate lag's reserve requirement, so the maximum per-site floor across the class is exact. Backward viability enforces all future classes on one cyclic state; it does not reveal future repair. A separate forward oracle checks each scenario's live incoming counter and candidate contract constraint, then explicitly enumerates signed flows and local generation. It matches 72 observed/hidden frontiers over 1,152 storage/rating choices plus generation controls. The previous RepairClocks work compared different trigger locations; this model fixes that trigger and varies knowledge of the contract lag. No physical system, operational timings or actual cost data are claimed.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
