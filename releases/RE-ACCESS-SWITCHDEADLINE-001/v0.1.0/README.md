# SwitchDeadline v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC · MIT.

SwitchJointPhase optimized the mean delay of keyboard-only scanning under a declared joint law of request and arrival phase. This extension asks whether a fixed scan order can reduce the fraction exceeding a declared deadline, even when it increases mean delay. It compares exact lexicographic orders: first minimize misses then mean, or first mean then misses. Arrival and target are user-supplied synthetic counts; a simultaneous end-of-dwell gate is available, and a wait equal to the deadline is not a miss.

For a completion phase c, use the cyclic delay from each arrival phase to that gate. The item's joint counts produce additive miss and delay costs. For any subset the last item's gate is determined by that subset's dwell sum, independent of internal order. Because lexicographic order is preserved when adding the same future cost, keep the lexicographically best prefix for every subset, try each possible final item and recover the complete witness. Repeat with the two objectives reversed.

A synthetic three-item, 27-case table uses an immediate deadline to isolate the tradeoff: earliest-on-average order misses 15/27, while deadline-first misses 14/27 but raises mean wait from 18/27 to 25/27 periods. An independent ticking clock enumerates all orders in 90 frozen cases and checks both objectives and witnesses. An isolated CLI checks the fixed example. This is modeled service policy, not hardware, participant experience or medical advice.
