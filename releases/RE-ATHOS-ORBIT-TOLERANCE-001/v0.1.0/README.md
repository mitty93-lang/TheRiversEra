# OrbitTolerance v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra

Find the longest generation outage guaranteed survivable at every start and a shortest failing interval.

ATHOS inverse of OrbitSpan. Supply [initial energy, capacity, steps] with nonnegative integers, initial at most capacity, and nonempty [generation, demand] pairs. Lossless storage spills after each step's consumption. Return [guaranteed duration, earliest shortest failing interval] with zero-based exclusive end. A failed nominal schedule returns [-1, []]. If every outage is survivable, return [schedule length, []].

The backward recurrence required[i] = max(0, required[i+1] + demand - generation) finds the least energy needed before each suffix. A requirement above capacity makes nominal operation impossible. An outage [i,j) survives exactly when nominal energy before i covers its total demand plus required[j]. Nonnegative generation means extending an outage cannot rescue failure. Starting it later cannot hurt. Therefore the earliest failing end is nondecreasing as the start advances. A single forward scan can retain that end, using prefix demand sums to test each interval in constant time. The shortest failing length minus one gives the guaranteed duration. Both time and storage are linear. The calculation assumes no leakage or charge rate limits.

## Quick start

Run `python main.py` with Python 3 and paste this JSON on standard input, then send EOF.

`[1, 2, [[1, 1], [1, 1], [1, 1]]]`

Expected JSON output is `[1, [0, 2]]`. Invalid input exits with code 2. The tool runs offline using the Python standard library. The examples are synthetic. Run `python test.py` to check the ordinary, invalid and regression fixtures and attribution. Rebuild with `python package.py OUTPUT.zip`.
