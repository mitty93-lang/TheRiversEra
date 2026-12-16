# OrbitSizing v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra

Size both initial reserve and finite storage for every budget of arbitrarily placed generation losses.

ATHOS extension of OrbitScatter. Supply [maximum lost steps, nonempty schedule of [generation, demand] pairs] with nonnegative integers. Budget cannot exceed schedule length. Return [least starting reserve, least capacity] for every budget from zero to the maximum. Generation can vanish at any subset of steps within budget. Storage is lossless and spills after demand.

Proof. For each fixed loss set, expanding the capacity clamp shows that survival requires and is guaranteed by covering every prefix deficit with starting reserve and every interval deficit with capacity. The interval maximum includes the prefix maximum, so the two minima are jointly attainable. Compute worst prefix and ending-interval deficits for each budget b. A normal step adds demand minus supply at budget b. A lost step adds only demand to the state at b minus one. Taking the larger value covers both possibilities. The interval state also permits restarting at zero. Running maxima over endpoints yield the required bounds. Descending budget order preserves prior-step states. Time is O(n(k+1)) and auxiliary space O(k+1). No leakage or charge rate limits are included.

## Quick start

Run `python main.py` with Python 3 and paste this JSON on standard input, then send EOF.

`[2, [[3, 0], [3, 0], [0, 2]]]`

Expected JSON output is `[[0, 2], [0, 2], [2, 2]]`. Invalid input exits with code 2. The tool runs offline using the Python standard library. The examples are synthetic. Run `python test.py` to check the ordinary, invalid and regression fixtures and attribution. Rebuild with `python package.py OUTPUT.zip`.
