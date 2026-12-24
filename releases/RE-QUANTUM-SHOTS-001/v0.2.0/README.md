# PauliShot Confidence Workbook v0.2.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## About
PauliShot is a classroom workbook for comparing saved synthetic binomial counts in the existing Rivers Era quantum-information research programme. The original tool produces one exact conservative Pauli confidence set from observed X, Y and Z fidelity counts. This workbook jointly analyzes up to 16 separately named simulated studies, allocating one family-wide confidence budget across every predeclared measured axis. It reports each feasible probability and average-fidelity interval and exact pairwise difference bounds. Students can distinguish evidence of a difference from an inconclusive ordering without turning point estimates into certainty.

## Quick start
Python 3.10+ standard library, offline:
```
python shot_workbook.py workbook-example.json
python -B -m unittest -v
```
The example describes two synthetic studies and an unobserved one. The first has all 120 successes in each of three axes; the second has 60 each. The first has a strictly higher simultaneously bounded model average fidelity, while comparison against the unobserved case is unresolved. All output is JSON.

## Worksheet
Supply confidence as a bounded rational string (for example "19/20") and studies as 1–16 objects. Each study contains a distinct name (letters, digits, underscores, hyphens) and shots, a dictionary of X/Y/Z axes containing integer [successes,total] (1–120 trials). Empty shot dictionaries represent unobserved studies. Input ≤32 KiB. A missing measured axis leaves it unrestricted. Invalid input exits 2.

For m total observed axes across the predeclared family, the original exact outward-rounded binomial inversion uses tail (1−confidence)/(2m). Bonferroni gives simultaneous coverage, without requiring independence across axes or studies; fixed binomial probabilities and independent identically distributed trials within each stated axis are required. The original simplex engine provides feasible Pauli probability and average fidelity endpoints. The report explicitly marks empty intersections. A difference between studies A and B is bounded by [lowA−highB,highA−lowB], and the ordering is reported as strictly higher only if the whole difference interval has the corresponding sign. Comparisons between inconsistent model sets return no difference. No data-dependent selection guarantee. The comparisons are about synthetic model parameters, not measurements of real devices.

Original single-study command: `python paulishot.py EXAMPLE.json`. The complete v0.1.0 archive is retained byte-identically alongside its source. This is educational mathematical inference, does not operate quantum equipment or provide physical device validation.

## Verification
Run `sha256sum -c SHA256SUMS`, the test suite and `python package.py ../rebuilt.zip`. Exact rational probability enumeration covers 512 joint outcomes across two independent fixed configurations (four axes, three shots each); the theorem establishes the family-wide guarantee. The original tests independently enumerate the original single-study configurations. The sample, malformed-input and inconsistent-model cases are included.

Read LICENSE-SYNTHICSOFT-ATTRIBUTION for the first-party grant and LICENSE/NOTICE-LEGACY for original MIT rights and credit.
