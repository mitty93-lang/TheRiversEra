# RatioBracket v0.1.0

Replace a long decimal or ratio with simpler fractions while tracking which side of the source value they fall on. RatioBracket finds the tightest lower and upper fraction, the nearest fraction, and exact one-sided errors under a denominator cap. This is useful for expressing measurements as familiar fractions without accidentally rounding a bound the wrong way.

Run `python3 -I -B ratiobracket.py EXAMPLE.json`. Inputs are exact integers or quoted decimal/fraction values, with max_denominator from 1 to 100,000 and at most two million target/denominator combinations. Ties choose smaller denominator, then lower value. Invalid input exits 2 with no JSON.

For each candidate denominator the integer floor and ceiling give its closest possible fractions on either side. Comparing those nearest candidates over all denominators proves both global one-sided bounds; the input is returned exactly when its reduced denominator is already permitted. No floating-point rounding enters the computation.

[Python's fractions documentation](https://docs.python.org/3/library/fractions.html#fractions.Fraction.limit_denominator) supplies the published 355/113 check for a decimal approximation to pi at cap 1,000. The test suite compares 533 signed targets/caps against CPython's independent nearest implementation and an exhaustive numerator/denominator oracle for both one-sided bounds.

ATHOS public mathematical research, 2026-12-15 06:40:07 UTC. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
