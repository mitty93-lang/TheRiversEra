# OrbitTieDiagnosticPhasePairs v0.1.0

A planner who shortens only one phase must choose between retaining all 66 reference diagnostic orders and gaining six new orders at the cost of two incumbents. If two distinct phases can each lose one tick, this tradeoff disappears: phase pairs 2+4, 3+4, and 3+5 each preserve all 66 and add six (72 total). Those are the exact nondominated pairs among the fifteen possibilities, measured by orders lost and gained, not total alone.

Three fixed twelve-tick input calendars, 76 eligible reference orders, one wrong flag and one visible erasure, three inspections, two recalls, six-tick retention, and diagnostic 4 at one service tick. The original reference set uses the incumbent one-phase cut and original service. No calendar gap can shrink below one tick. This is exact for the synthetic example; it does not estimate actual deployment costs.

Run `python diagnostic_phase_pairs.py` to print the frontier (CLI phase indexes start at zero) and `python -m unittest -v` for 1,216 independent order/schedule comparisons across the incumbent and all fifteen paired cuts. The test oracle explicitly accumulates elapsed ages and flag histories, rather than substituting the production recursion. Prior phase-retention commit: 089a304f27bded83ac75f0923ad309e49e76f5d8.

Adam Joseph Rivers, CEO and Founder, Synthicsoft Labs LLC. Original source MIT.
