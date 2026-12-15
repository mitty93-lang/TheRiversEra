# OrbitGap v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra

Compute minimum initial energy for one contiguous generation outage of a specified duration.

ATHOS finite-horizon model. Input is [duration, steps] with a positive integer duration no longer than the schedule and nonnegative integer [generation, demand] pairs. Generation arrives before consumption. Return the least starting reserve for lossless unbounded storage. The outage removes all generation in one contiguous interval of that duration. For each prefix, add the largest generation loss attainable within that prefix to cumulative demand minus generation. Nonnegative generation allows every partial interval to extend to a full interval within the prefix when the prefix is long enough. Shorter prefixes can be covered completely. A rolling sum and running maximum therefore give the exact loss. The largest adjusted deficit or zero suffices for all intervals and is necessary for an interval attaining that deficit. Runtime is linear with constant auxiliary space. Finite storage and recharge limits require a different model.

## Quick start

Run `python main.py` with Python 3 and paste this JSON on standard input, then send EOF.

`[2, [[4, 1], [1, 3], [2, 1]]]`

Expected JSON output is `4`. Invalid input exits with code 2. The tool runs offline using the Python standard library. The examples are synthetic. Run `python test.py` to check the ordinary, invalid and regression fixtures and attribution. Rebuild with `python package.py OUTPUT.zip`.
