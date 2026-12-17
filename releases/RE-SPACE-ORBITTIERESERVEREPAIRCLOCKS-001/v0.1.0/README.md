# OrbitTieReserveRepairClocks v0.1.0

**An earlier local recovery clock can reduce cost when it also ends the hold sooner.** Keep both directional outage calendars, both reserve floors and both two-boundary hold lengths unchanged. When recovery is counted only after both directions are available, the exact worked frontier is storage cost 10 with no transfer. If each site's two-boundary hold starts after its own incoming direction recovers, cost 7 with A-to-B rating one becomes possible; cost 8 with only reverse rating one is another option. Waiting for both directions prolongs the checks through a later demand slot. The clocks change the service contract rather than improving equipment.

Each declared calendar is `[common onset, A-to-B loss duration, B-to-A loss duration]`; a zero directional duration means that direction is never lost. A fully healthy scenario is included and has no special reserve obligation. The common clock starts at full directional restoration. The incoming clock starts when the direction carrying energy toward that site returns, or at the observed onset when its incoming direction never failed. Both clocks count healthy completed slots. No scenario can extend the clock beyond the declared horizon. Demand, free curtailment and lossless signed transfers remain exact; a common initial stock must be restored.

```sh
python -I -B tie_reserve_repair_clocks.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

The backward information-set recursion uses identical current and past availability across branches that share decisions; it does not anticipate repair. It certifies nondominated triples (installed storage cost, A-to-B rating, B-to-A rating) for each clock. An independent forward oracle uses online counters rather than absolute deadline arrays and explicitly enumerates local generation and signed transfers. It verifies 72 complete frontiers across 1,152 storage/rating choices, plus matched supply tests. As the beginning and end shift together, neither finite hold interval generally contains the other. The study is synthetic, not a physical link test.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
