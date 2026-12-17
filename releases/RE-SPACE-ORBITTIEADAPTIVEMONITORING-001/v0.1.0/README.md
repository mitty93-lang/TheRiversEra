# OrbitTieAdaptiveMonitoring v0.1.0

A fixed monitor might be scheduled to read on two outage slots even though the first reading already tells one branch everything it needs. Can it buy fewer readings in the worst case while keeping the same decision information? This calculation compares exact adaptive and precommitted schedules under the **same** cost rule: a reading is charged only when the tie is down and the marker is actually queried. The earlier OrbitTieCheckpointMonitoring minimizes prices on fixed reserved slots; the present comparison charges actual readings and gives both strategies that same accounting.

Each listed calendar describes one outage interval and one low-efficiency marker. Tie availability is always visible. When the tie is up, so is the marker. When the tie is down, the monitor decides whether to pay for that slot's marker after seeing current availability and everything it saw earlier. At each checkpoint, its observation history must distinguish exactly the same pairs as full monitoring. Perfect recall prevents a distinction from vanishing; the scope stops at the last listed checkpoint.

The exact adaptive calculation groups remaining calendars by current free signals. In each down group it tries both buying and skipping. Buying gives separate child groups for the two possible readings; skipping leaves the group unchanged. Any group that merges calendars distinguished by the full history at a checkpoint is rejected. For each choice, the robust cost is the current reading cost plus the largest optimal continuation cost over its possible children. Free-signal groups can make their choices independently because the operator sees which group occurred. Taking the best choice in every group and then the highest cost across groups proves the recursion. For the fixed comparator, every slot mask is tested against the same checkpoint partition criterion and billed using the highest actual cost over all calendars.

In the four-slot worked fixture, all four slots are checkpoints and each reading costs one. Calendars with an outage starting at slot 0 require distinguishing markers at slot 0; those with an outage starting at slot 1 need a read at slot 1. A fixed schedule must arm both slots, and calendars down from slot 0 through slot 1 make it pay twice. The adaptive monitor reads at slot 0 only on the first outage family, then skips those already distinguished calendars at slot 1; it reads at slot 1 for the second family. This gives exact worst-case cost one instead of two. The included policy tree records branch-specific decisions and is checked by replay.

An independent forward simulator enumerates buying choices for every currently distinguished outage group rather than using the backward cost recursion. It verifies 48 generated supports and replays every returned policy to check the paid cost and checkpoint partitions. The example and prices are synthetic. This is a finite information-equivalence and reading-cost result, not a claim about measured hardware or reserve savings. Runtime is exponential in horizon; the solver bounds it to 12 slots.

```sh
python -I -B adaptive_tie_monitoring.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
