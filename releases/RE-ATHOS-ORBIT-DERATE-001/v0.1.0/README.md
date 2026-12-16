# OrbitDerate v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra

Size storage for partial generation losses with unequal event weights and changing reserve targets.

ATHOS finite energy storage research. Input [budget, nonempty schedule of [normal generation, demand, minimum ending charge, event weight, reduced generation]]. Use nonnegative integers, positive weights, reduced generation at most normal generation and budget 0 through 10000. A subset of steps with total weight at most budget can use reduced instead of normal generation. Output [least initial charge, least capacity] for each budget from zero through the requested value. Storage is lossless, spills after demand and has no power limits.

Proof. Expanding the capacity clamp shows that the charge after each step is the minimum of initial charge minus prefix deficit and capacity minus each suffix deficit including the empty suffix. Add the required charge at that endpoint to each deficit for the corresponding bounds. Maximize over endpoints and allowed subsets. The capacity bound dominates the initial bound because a prefix is also a suffix of itself. For each budget, take the larger deficit from normal operation at the same budget or reduced generation at the budget minus event weight. Permit zero for the empty suffix. Descending budget updates preserve previous states. Time O(n(k+1)), storage O(k+1).

## Quick start

Run `python main.py` with Python 3 and paste this JSON on standard input, then send EOF.

`[2, [[5, 0, 3, 2, 1], [0, 2, 0, 1, 0]]]`

Expected JSON output is `[[0, 3], [0, 3], [2, 3]]`. Invalid input exits with code 2. The tool runs offline using the Python standard library. The examples are synthetic. Run `python test.py` to check the ordinary, invalid and regression fixtures and attribution. Rebuild with `python package.py OUTPUT.zip`.
