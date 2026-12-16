# OrbitCooldown v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra

Size energy storage when any two generation disruptions must have at least one normal step between them.

ATHOS finite storage research. Input [maximum budget, nonempty list of [generation, demand, minimum ending charge, modes]]. Use nonnegative integers with budget through 10000. A mode is [positive weight, reduced generation at most normal]. Each step runs normally for zero weight or uses one listed mode. No consecutive steps may use modes. Total weight cannot exceed budget. Output [least initial charge, least capacity] for every budget from zero through maximum. Demand precedes spill. Storage has no rate limits or leakage.

Proof. Expanding the capacity clamp gives the minimum of initial charge minus prefix deficit and capacity minus every suffix deficit including the empty suffix. Adding the endpoint charge target to each deficit gives necessary and sufficient bounds. Maximize over endpoints and allowed schedules. The full prefix is a suffix of itself, so the capacity bound covers initial charge. Keep worst deficits for all endings and separately for normal endings. A normal step extends any ending. A mode extends only a normal ending at the budget reduced by its weight. The initial empty history permits a first-step mode. Descending updates preserve those smaller-budget states. Suffixes can restart at zero. Time O((steps + total modes)(budget+1)), space O(budget+1).

## Quick start

Run `python main.py` with Python 3 and paste this JSON on standard input, then send EOF.

`[2, [[2, 2, 0, [[1, 0]]], [2, 2, 0, [[1, 0]]]]]`

Expected JSON output is `[[0, 0], [2, 2], [2, 2]]`. Invalid input exits with code 2. The tool runs offline using the Python standard library. The examples are synthetic. Run `python test.py` to check the ordinary, invalid and regression fixtures and attribution. Rebuild with `python package.py OUTPUT.zip`.
