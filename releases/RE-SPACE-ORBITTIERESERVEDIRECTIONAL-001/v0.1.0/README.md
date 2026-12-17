# OrbitTieReserveDirectional v0.1.0

**A symmetric peak can hide the need for reverse transfer.** In this synthetic two-store example, both sites must hold one reserve unit for two consecutive healthy slots after repair. If B starts first, storage cost 5 needs one unit of rating in each direction. If reverse transfer is unavailable, the cheapest feasible choice costs 7 and needs only A-to-B rating one. With neither direction available, cost rises to 8. The first two choices both have symmetric maximum rating one, but their contracts are not interchangeable. If A starts first, cost 5 already works with no transfer.

The model has separate nonnegative rating menus `[A-to-B options, B-to-A options]`, zero flow during outages, and lossless integral energy conservation. For each fixed reserve schedule on the same physical inputs, it returns the nondominated triples (installed storage price, A-to-B rating, B-to-A rating). Hard demand, cyclic initial/final stock, free curtailment, and observation of only current/prior physical rows are unchanged. Storage cost and ratings are separate objectives, not a combined price.

```sh
python -I -B tie_reserve_directional.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

A backward exact viability recursion computes winning joint inventories and intersects future viable sets across indistinguishable current histories. For each transition, the simultaneous local conservation inequalities reduce to an interval on signed transfer. Its intersection with the asymmetric rating bounds is necessary and sufficient. The independent forward oracle explicitly enumerates local supply, signed transfers and healthy-time counters; it matches 144 full three-objective frontiers over 3,456 declared storage-rating combinations, plus the worked and matched generation controls.

OrbitTieReserveStagger compares start schedules under one symmetric rating. This extension keeps those schedules fixed and separates the directional capacities within each. No physical link, real energy rates, losses, power transients or orbital operations are claimed.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
