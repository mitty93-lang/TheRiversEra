# OrbitFloor v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra

Size initial charge and storage to guarantee a terminal reserve despite arbitrary generation losses.

ATHOS finite storage study. Input [loss budget, terminal reserve, nonempty list of [supply, demand]]. All quantities are nonnegative integers. Budget cannot exceed schedule length. A lost step removes its entire supply. After demand, excess above capacity spills. The model omits leakage and rate limits. Return [minimum initial charge, minimum capacity] for each budget from zero through the requested one.

Proof. Append one step with zero supply and demand equal to the terminal reserve. Surviving that step is equivalent to ending the original schedule with at least the reserve. Losing its zero supply changes nothing. Expanding the storage clamp recursively, each ending charge is the minimum of initial charge minus cumulative deficit and capacity minus any suffix deficit. Thus the largest positive prefix deficit and largest positive interval deficit over all loss placements are necessary and jointly sufficient. The latter dominates the former. At each endpoint, either add demand minus supply to the same budget or add demand to the previous smaller budget. An interval can also restart at zero. Descending updates preserve the previous endpoint. Time O((n+1)(k+1)), auxiliary space O(k+1).

## Quick start

Run `python main.py` with Python 3 and paste this JSON on standard input, then send EOF.

`[1, 2, [[4, 0], [0, 1]]]`

Expected JSON output is `[[0, 3], [3, 3]]`. Invalid input exits with code 2. The tool runs offline using the Python standard library. The examples are synthetic. Run `python test.py` to check the ordinary, invalid and regression fixtures and attribution. Rebuild with `python package.py OUTPUT.zip`.
