# OrbitScatter v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra

Determine starting reserve for any placement of up to a specified number of lost generation steps.

ATHOS finite-horizon extension of OrbitStartMap. Supply [maximum losses, capacity, steps]. Use nonnegative integers and nonempty [generation, demand] pairs. Maximum losses cannot exceed the number of steps. Return a list indexed by allowed loss count, giving minimum initial energy or null if impossible. Losses may be separated. Storage is lossless with spill after demand.

Work backward from zero terminal reserve. With b losses available, surviving a normal step requires demand minus generation plus the next requirement for b. Surviving a lost step requires demand plus the next requirement for b-1. The maximum of applicable requirements and zero is necessary and sufficient, since larger starting energy cannot hurt. Any requirement above capacity is impossible. The algorithm carries capacity plus one as a sentinel and propagates impossibility before crediting supply. Induction over the remaining horizon establishes exactness. For n steps and budget k it uses O(n(k+1)) time and O(k+1) auxiliary space.

## Quick start

Run `python main.py` with Python 3 and paste this JSON on standard input, then send EOF.

`[2, 2, [[1, 1], [1, 1], [1, 1]]]`

Expected JSON output is `[0, 1, 2]`. Invalid input exits with code 2. The tool runs offline using the Python standard library. The examples are synthetic. Run `python test.py` to check the ordinary, invalid and regression fixtures and attribution. Rebuild with `python package.py OUTPUT.zip`.
