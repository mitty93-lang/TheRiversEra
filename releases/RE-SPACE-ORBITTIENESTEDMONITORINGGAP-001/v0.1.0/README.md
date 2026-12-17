# OrbitTieNestedMonitoringGap v0.1.0

Adaptive monitoring can need just one reading per history while a fixed schedule pays for every slot on its worst history. This release constructs an exact scalable separation under the same actual-reading charges as OrbitTieAdaptiveMonitoring. All slots are decision checkpoints. Current tie availability is always free, and the marker is visible for free while the tie is up.

Choose m outage starts, numbered 0 through m−1, and let every outage end immediately before slot m. Each start j has two otherwise identical calendars: the low-efficiency marker occurs at slot j or slot m. Include the healthy nominal calendar. At slot j the two calendars for start j give the same free history and differ only in the current paid marker. To match full monitoring at that checkpoint, any valid policy must buy the reading in that family. Thus a fixed schedule must arm all m start slots. The history starting at 0 stays down for those slots and is billed for every one. Buying only when the first down slot arrives is enough for the adaptive policy: availability distinguishes different starts, the paid reading distinguishes that start's pair, and perfect recall retains the distinction. Every valid adaptive policy pays the price of the first down slot on its corresponding family. With arbitrary positive slot prices, fixed worst cost is exactly the sum and adaptive worst cost exactly the maximum. Unit prices give an exact m-to-1 gap.

An independent test constructs literal full and measured observation prefixes and exhaustively enumerates every fixed mask on 32 bounded price profiles, giving 4,080 checks. It replays the adaptive policy on all of their histories. The formula is for the nested family, not a claim about an arbitrary outage process, stochastic cost, or physical equipment.

```sh
python -I -B nested_gap.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
