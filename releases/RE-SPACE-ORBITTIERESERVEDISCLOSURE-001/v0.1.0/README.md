# OrbitTieReserveDisclosure v0.1.0

**A correct confirmation can arrive one slot too late to replace reverse capacity.** In a matched six-slot synthetic system, two alternative lag pairs identify which site counts its reserve boundary later. Knowing either component before slot 1 is acted on makes cost 5 feasible with forward rating one and no reverse rating. If that same fact arrives at slot 2, the cost-five design again needs both directions; forbidding reverse requires storage cost 7. Slots are indexed from zero. The benefit of the disclosed information is conditional on the declared lag profiles. Adding a third, both-early contract pair removes the benefit in this fixture even when both values are known from the start.

## Model and usage

Every scenario declares physical outage onsets, independent directional repair durations and a fixed pair of reserve-date offsets. Early or late disclosure changes what the controller knows, not physical rows, repair times, costs, reserve durations or realized contracts. A lag disclosure gives that site's exact component before the action at that slot; giving the horizon as a reveal time means never. Components may be redundant because the permitted lag pairs are common knowledge. The same initial inventory remains fixed across all cases and must be restored. Integer conservation, free curtailment, lossless transfer and hard mandatory demand remain assumed.

```sh
python -I -B tie_reserve_disclosure.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Backward viability closes over observable histories; in a shared class the componentwise maximum floor is exactly the requirement for one action to satisfy all possible contracts. Advancing a disclosure cannot hurt because a controller can ignore it until the original time. It does not necessarily improve feasibility: physical supply and cycle termination still constrain each branch even with full information. The independent forward oracle tracks actual incoming recovery ages, branches on disclosures only as they arrive and enumerates resource actions directly. It checks 96 disclosure-time frontiers across 1,536 design choices plus the equal/late timing and changed contract support controls. This extends the previous early-versus-hidden confirmation result by finding a sharp last-useful boundary on the declared time menu. No actual physical operations or cost evidence are asserted.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
