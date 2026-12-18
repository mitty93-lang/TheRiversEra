# OrbitTieDiagnosticForwardPairs v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

At expiry six, shorten two distinct forward positions by one tick wherever each original gap exceeds one. Keep the original recall durations, the same 76 reference orders, and the original rule allowing one wrong and one visibly missing flag on a realized path.

Three pairs reach 72 retained orders, both blind and with four timing flags: positions (2,4), (3,4), and (3,5). Across all 15 pairs, only shortening positions (4,6) benefits from the reports, improving 66 to 70. That local gain does not change the overall optimum. The comparison distinguishes useful instrumentation at one design from an improvement in the best attainable design. Position numbers are one-based.

Independent literal relative-age and report-prefix enumeration verifies all 2,280 pair/order/observation cases. Run python -m unittest -v. This synthetic scheduling benchmark is not a field result.
