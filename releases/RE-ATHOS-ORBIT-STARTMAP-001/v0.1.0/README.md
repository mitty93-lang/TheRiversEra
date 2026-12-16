# OrbitStartMap v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra

Compute minimum starting energy for each possible outage position at fixed storage capacity.

ATHOS extension of OrbitExposure. Supply [duration, capacity, steps]. Use positive duration up to the schedule length, nonnegative integer capacity and nonnegative integer [generation, demand] pairs. Output entries follow outage start order. Each is the minimum feasible initial energy or null if impossible. Lossless storage spills after demand. A single outage removes generation throughout the interval.

Backward recursion gives the minimum energy required after the outage for the normal suffix. A requirement above capacity marks the suffix infeasible. Add the outage demand to that requirement to obtain the energy needed at outage start. At any prefix boundary, energy equals the lesser of the full-start trajectory and the initial energy plus cumulative net generation. This follows by induction through the capacity clamp. If full-start energy is insufficient, no initial state works. Otherwise the exact minimum is the larger of the worst preceding cumulative deficit and the boundary requirement minus cumulative net generation. A failed full-start prefix rules out all later starts. Prefix sums and one backward and one forward pass give linear time and space.

## Quick start

Run `python main.py` with Python 3 and paste this JSON on standard input, then send EOF.

`[1, 2, [[2, 1], [0, 1], [1, 1]]]`

Expected JSON output is `[2, 0, 1]`. Invalid input exits with code 2. The tool runs offline using the Python standard library. The examples are synthetic. Run `python test.py` to check the ordinary, invalid and regression fixtures and attribution. Rebuild with `python package.py OUTPUT.zip`.
