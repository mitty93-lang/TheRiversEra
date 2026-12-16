# OrbitExposure v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra

Count survivable outage starts at every duration for a finite energy schedule.

ATHOS extension of OrbitTolerance. Supply [initial energy, capacity, steps] with nonnegative integers, initial at most capacity and nonempty [generation, demand] pairs. Return a list indexed by outage duration from zero through the schedule length. Entry zero is one for a viable nominal schedule and zero otherwise. At duration d above zero, the count is out of n-d+1 possible starts. These are exact counts under a lossless, spill-after-demand model with a single contiguous outage. They do not assign probabilities to actual outages.

The backward minimum reserve before a step equals max(0, demand minus generation plus the required reserve after it). If a requirement exceeds capacity or starting reserve is insufficient, even the nominal schedule fails. Otherwise an outage from i to j exclusive succeeds exactly when stored energy at i covers the interval demand plus the suffix requirement at j. Extending a failure cannot restore supply. Moving the start later cannot hurt because normal supply is nonnegative and the capacity clamp is monotone. The first failing end is therefore nondecreasing across starts. A forward scan retains that end, using cumulative demands for constant-time interval tests. Every start contributes one to durations one through its maximum safe length. A difference array sums these contributions in linear time and space.

## Quick start

Run `python main.py` with Python 3 and paste this JSON on standard input, then send EOF.

`[1, 2, [[1, 1], [1, 1], [1, 1]]]`

Expected JSON output is `[1, 3, 0, 0]`. Invalid input exits with code 2. The tool runs offline using the Python standard library. The examples are synthetic. Run `python test.py` to check the ordinary, invalid and regression fixtures and attribution. Rebuild with `python package.py OUTPUT.zip`.
