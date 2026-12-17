# OrbitTieReserveCoupledDelivery v0.1.0

**The same outage and delivery-loss calendars can price differently when their joint timing changes.** In the controlled B-first reserve example, one-slot outages and half-forward-delivery conditions can each occur at slot 0 or slot 1. If they coincide, storage price 5 remains feasible at sent-energy ratings (1,1). If the two events are at opposite slots, the least price is 7 with ratings (2,1). Requiring all four crossed combinations has the same price-seven minimum. All three comparisons have exactly the same allowed outage starts and low-efficiency slots. Their pairing changes the feasible frontier.

Every joint branch declares `[outage first slot, outage length, low-efficiency slot]`. A separate healthy, normal-efficiency branch is always present. Storage is cyclic with a common initial inventory; signed sending capacities, mandatory demand and fixed reserve windows are shared. Delivered energy is the floor of rational efficiency times integer sent amount. Current availability and efficiency state are observable even in an inactive slot; future contingency pairing is not. With a down tie no transfer is allowed, so simultaneous low efficiency has no direct energy effect during that slot.

```sh
python -I -B tie_reserve_coupled_delivery.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

The exact backward solver makes shared decisions across indistinguishable physical histories and intersects all continuation branches. A separate exact forward oracle enumerates possible storage, local generation, health counters and signed delivered-energy transitions, verifying 144 frontiers and 5,184 storage/rating choices. In the worked fixture A-first remains feasible at price 5 without any transfer across all couplings. A larger uncertainty set cannot improve its feasible frontier, but treating the marginals as independent combinations may be strictly more conservative than the declared joint support. This is a finite synthetic comparison, not a claim about correlated equipment failures or arbitrary real costs.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
