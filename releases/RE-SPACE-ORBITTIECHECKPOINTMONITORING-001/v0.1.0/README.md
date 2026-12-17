# OrbitTieCheckpointMonitoring v0.1.0

**Choose the cheapest outage-time readings that retain all the information needed at declared decision slots.** OrbitTieMonitoringBudget keeps the full observation partitions at every slot. If decisions wait for specific checkpoints, a reading that separates two possibilities now can sometimes be replaced by a cheaper one before the decision. This exact finite solver finds the minimum-cost precommitted monitoring schedule for that different objective.

Each declared calendar specifies the start and length of a tie outage and the one low-efficiency marker slot. A healthy nominal calendar is included. Tie availability is always visible, and the marker is always visible when the tie is up. During an outage, a chosen monitoring slot reveals the marker. At each listed checkpoint the controller can use everything it has seen through that slot. The test is whether the same pairs of calendars are indistinguishable as under full monitoring at each checkpoint. The policy has perfect recall; a separation at one checkpoint persists thereafter.

For a pair, find its first checkpoint at which full monitoring distinguishes the calendars. If any ordinary observation already distinguishes them by then, nothing must be monitored for that pair. Otherwise at least one differing marker slot while both ties are down, up to and including that checkpoint, is required. Such slots form a set of interchangeable observations for this pair. Taking at least one slot from every pair's set is necessary, and it is sufficient because subsequent checkpoints retain the distinction. If one set is contained in another, hitting the smaller automatically hits the larger. The code branches on one unhit essential set, tries each member, and selects the best terminal mask by total cost, fewer readings, then lexicographic slot order. Nonnegative costs make readings outside all obligations unnecessary. Runtime is exponential in the bounded horizon (at most 16 slots); this is an exact small-instance method.

In the worked four-slot case, one indistinguishable pair can be separated by slot 0 or 1, and another by slot 1 or 2. If decisions wait until slot 3, monitoring slot 1 alone is enough when each reading costs one. When slot 1 costs three and slots 0 and 2 cost one each, the exact optimum switches to slots 0 and 2 at cost two. If decisions occur at every slot, the unit-price optimum instead monitors slots 0 and 1. Put another way, preserving the same checkpoint information can favor extra readings if they are cheaper.

An independent oracle rebuilt the full partitions literally for every mask on 72 generated supports, comparing 3,024 candidate schedules. The theorem does not preserve information at intervening times, and it does not claim that a particular storage cost needs every available distinction. The calendars and costs are synthetic.

```sh
python -I -B tie_checkpoint_monitoring.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
