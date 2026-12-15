# OrbitDrop v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra

Compute the minimum starting reserve that tolerates loss of any one generation step.

ATHOS finite-horizon storage model. Supply a nonempty sequence of [generation, demand] nonnegative integer energy pairs. Output is the least initial energy for lossless storage with no upper bound and generation available before each withdrawal. A single outage cancels one generation value. At prefix t the maximum deficit is cumulative demand minus cumulative generation plus the largest generation in that prefix. A smaller reserve fails at the corresponding prefix when that largest step drops out. Taking the maximum over prefixes and zero is sufficient for every outage. This gives a linear pass with constant extra space. A finite upper capacity would change this result.

## Quick start

Run `python main.py` with Python 3 and paste this JSON on standard input, then send EOF.

`[[4, 1], [1, 3], [2, 1]]`

Expected JSON output is `3`. Invalid input exits with code 2. The tool runs offline using the Python standard library. The examples are synthetic. Run `python test.py` to check the ordinary, invalid and regression fixtures and attribution. Rebuild with `python package.py OUTPUT.zip`.
