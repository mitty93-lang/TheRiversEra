# OrbitSpill v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra

Size both starting reserve and finite storage capacity for loss of any single generation step.

ATHOS finite schedule. Supply nonnegative integer [generation, demand] pairs. Return [minimum initial energy, minimum capacity]. Energy is updated as min(capacity, prior energy + supply - demand), with spill after demand and failure below zero. One supply may vanish. For a fixed outage the expanded recurrence is the minimum of initial energy minus each prefix deficit and capacity minus each suffix deficit ending at the current step. Thus the largest prefix deficit requires initial energy and the largest interval deficit requires capacity, including the initial energy. Both bounds are sufficient simultaneously. On each prefix the worst lost supply is its largest generation. For an interval ending now, either the loss occurred earlier and we extend its deficit, or it occurs now and we extend the ordinary deficit by the full demand. Clamping at zero permits a fresh interval. Taking the maximum over endpoints gives the robust capacity in linear time and constant auxiliary space. No leakage or rate limits are modeled.

## Quick start

Run `python main.py` with Python 3 and paste this JSON on standard input, then send EOF.

`[[5, 0], [5, 0], [0, 3]]`

Expected JSON output is `[0, 3]`. Invalid input exits with code 2. The tool runs offline using the Python standard library. The examples are synthetic. Run `python test.py` to check the ordinary, invalid and regression fixtures and attribution. Rebuild with `python package.py OUTPUT.zip`.
