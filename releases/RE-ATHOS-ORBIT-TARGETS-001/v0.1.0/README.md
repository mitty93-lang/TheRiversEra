# OrbitTargets v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra

Guarantee a different minimum stored energy after every step despite arbitrary generation losses.

ATHOS storage research. Input [loss budget, nonempty schedule of [generation, demand, minimum ending charge]]. Use nonnegative integers and a budget no larger than the schedule length. Losing a step removes all its generation. Excess spills after demand, with no leakage or power limits. Each target constrains stored energy without consuming it. Output [least initial charge, least capacity] for every loss budget from zero through the specified maximum.

Proof. For any fixed losses, expanding the capacity clamp gives charge at each endpoint as the minimum of initial charge minus prefix deficit and capacity minus each suffix deficit including the empty suffix. Add that endpoint's target to the prefix deficit for the initial bound and to the maximum suffix deficit for the capacity bound. Taking maxima over all endpoints and loss patterns is necessary and sufficient. The capacity bound dominates the initial bound. For each budget the worst deficit either extends a prior deficit by demand minus generation or extends the previous smaller budget by demand alone. A suffix can also restart at zero. Descending updates preserve the prior step. Time O(n(k+1)), storage O(k+1).

## Quick start

Run `python main.py` with Python 3 and paste this JSON on standard input, then send EOF.

`[1, [[5, 0, 3], [0, 2, 0]]]`

Expected JSON output is `[[0, 3], [3, 3]]`. Invalid input exits with code 2. The tool runs offline using the Python standard library. The examples are synthetic. Run `python test.py` to check the ordinary, invalid and regression fixtures and attribution. Rebuild with `python package.py OUTPUT.zip`.
