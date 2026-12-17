# OrbitTieReserveDirectionalFault v0.1.0

**A two-slot interruption can have a different storage price depending on which direction goes down.** In the synthetic six-slot fixture, reserving against unavailable A-to-B transfer over the two specified slots requires storage cost 8 and only B-to-A rating one. Reserving against unavailable B-to-A transfer over those same slots permits cost 7 with installed rating one both ways. At cost 8, covering either directional outage or joint outage adds no premium in this specific fixture. Direction and retained capability matter even when the downtime length is identical.

## Model and commands

The design precommits fixed site reserve deadlines and hold durations, storage capacities, and separate directional ratings. Each contingency has one observed contiguous direction-loss block and one declared mode: A-to-B unavailable, B-to-A unavailable, or both. The healthy branch has no post-fault floor. In a failed branch, reserve recovery begins after both directions are restored; the specified floor holds at completed healthy-slot boundaries. There is one shared cyclic starting stock across allowed scenarios and no foreknowledge of future availability. Integer energy, lossless storage and transfer, free curtailment and mandatory demand remain assumed. The mode is an input abstraction for a synthetic study, not an assertion about electrical equipment.

```sh
python -I -B tie_reserve_directional_fault.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

The backward inventory solver forms classes of common histories from observed direction flags and current generation/load. It intersects each possible future viable set before selecting a signed transfer and then compares nondominated (storage price, A-to-B rating, B-to-A rating) points. A separate forward control simulates directional fault bits, advances a healthy counter and enumerates local usage and signed transfers. It confirms 144 full frontiers across 2,304 candidate menu choices, plus matched local generation interventions. This models directional availability changing in time, not merely static directional ratings from OrbitTieReserveDirectional. No hardware or actual field measurements.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
