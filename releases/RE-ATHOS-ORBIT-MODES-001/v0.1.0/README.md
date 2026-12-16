# OrbitModes v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra

Size storage when each step admits several mutually exclusive levels of generation loss.

ATHOS finite storage study. Input [maximum budget, nonempty list of [generation, demand, required ending charge, modes]]. Use nonnegative integers, budget through 10000. A mode is [positive weight, reduced generation no greater than normal]. Each step can run normally for zero weight or use one listed mode. Combined weight cannot exceed budget. Demand precedes spill. Storage is lossless with no rate limits. Return [minimum initial charge, minimum capacity] for every budget from zero through maximum.

Proof. Expanding the storage clamp yields the minimum of initial charge minus prefix deficit and capacity minus each suffix deficit including the empty suffix. Adding the endpoint reserve to those deficits gives necessary and sufficient bounds. Take their maxima over endpoints and feasible mode sequences. Capacity dominates the initial bound because the full prefix is a suffix of itself. Each deficit recurrence uses either normal supply or one mode at the prior endpoint with its weight subtracted from the available budget. Descending budget order and positive weights prevent combining two modes at one step. The suffix may restart at zero. Time O((steps + total modes)(budget+1)), auxiliary space O(budget+1).

## Quick start

Run `python main.py` with Python 3 and paste this JSON on standard input, then send EOF.

`[2, [[4, 0, 0, [[1, 2], [2, 1]]], [0, 3, 0, []]]]`

Expected JSON output is `[[0, 3], [1, 3], [2, 3]]`. Invalid input exits with code 2. The tool runs offline using the Python standard library. The examples are synthetic. Run `python test.py` to check the ordinary, invalid and regression fixtures and attribution. Rebuild with `python package.py OUTPUT.zip`.
