# OrbitWeighted v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra

Size energy storage for unequal generation-loss weights and changing reserve targets.

ATHOS finite storage experiment. Input [budget, nonempty schedule of [generation, demand, required ending charge, loss weight]]. Use nonnegative integers, positive weights and budget 0 through 10000. Budget bounds total weight of steps whose generation vanishes. Weights express a scenario constraint, not probabilities. Each step satisfies demand before spilling excess. There is no leakage or rate limit. Output [least initial charge, least capacity] for each budget from zero to the requested value.

Proof. Expanding the capacity clamp at each endpoint gives the minimum of initial charge minus prefix deficit and capacity minus every suffix deficit including the empty suffix. Adding the endpoint target to each deficit gives necessary and sufficient bounds. Taking maxima over endpoints and admissible loss sets yields both minima jointly since suffixes include the full prefix. A normal step adds demand minus supply to the current budget state. Losing that step adds only demand to the previous endpoint at budget reduced by its weight. Maximize over both and allow the suffix to restart at zero. Descending updates preserve previous endpoints. Time O(n(k+1)) and auxiliary storage O(k+1).

## Quick start

Run `python main.py` with Python 3 and paste this JSON on standard input, then send EOF.

`[2, [[5, 0, 3, 2], [0, 2, 0, 1]]]`

Expected JSON output is `[[0, 3], [0, 3], [3, 3]]`. Invalid input exits with code 2. The tool runs offline using the Python standard library. The examples are synthetic. Run `python test.py` to check the ordinary, invalid and regression fixtures and attribution. Rebuild with `python package.py OUTPUT.zip`.
