# OrbitRiskWindow v0.1.0

Find which values of a shared orbital transition parameter are certified to keep first-shortfall risk at or below a declared limit. CubicOrbit bounded the maximum over the entire parameter domain; this extension inverts the risk threshold and reports a rigorously classified partition, retaining unknown intervals instead of guessing boundary locations.

In the bundled illustrative three-transition model, risk p²(1−p) is tested against 1/8. At depth seven, the exact length of the safe parameter set is proven between **11/16 and 45/64**. The remaining unresolved length is **1/64**, split between two rational intervals. The evaluated boundary p=1/2 is exactly at tolerance and therefore allowed. The independently known safe-set length in this fixture is (5−√5)/4; the tests enclose it without floating-point arithmetic. The program does not assume where or how many roots an unresolved cell contains.

## Model and meaning

One scalar p is fixed throughout the finite trajectory, with affine transition probabilities and an initially full lossless integer-joule store. Fully modeled transition outcomes remove or add energy; surplus clips, and first overdraw is absorbing. Exact propagated live mass yields a polynomial of degree at most three. No estimated probabilities, flight logs, power swings within a transition, or hardware qualification are implied.

Subtract the risk limit from the exact polynomial. Each closed subinterval's Bernstein control coefficients enclose the shifted risk because the Bernstein basis is nonnegative and sums to one. If the maximum control is zero or less, the entire cell is within tolerance. If the minimum control is strictly positive, the entire cell exceeds tolerance. Otherwise split at the exact midpoint using de Casteljau and repeat within the requested depth. Leaves form a partition with disjoint interiors and shared endpoints. A sound individually evaluated equality point may also lie at the edge of an unresolved cell. The sum of certified within-tolerance cell widths is an inner length bound, and adding all unresolved cell widths yields an outer length bound. Increasing depth cannot discard a certificate; inner length cannot shrink, outer length cannot grow. Unknown cells may simply reflect the depth limit and are neither proven hazardous nor root certificates. Isolated equality points have length zero.

Primary research background: Bernard Mourrain, Fabrice Rouillier and Marie-Françoise Roy, *The Bernstein Basis and Real Root Isolation*, https://library.slmath.org/books/Book52/files/24roy.pdf . Their treatment motivates the Bernstein subdivision background; this package does not implement a general root isolation algorithm or use real mission data. The originality is the orbital first-shortfall window inversion and test evidence; the CubicOrbit numerical dependency is preserved unchanged.

## Reproduce

Python 3.10+ and no third-party packages. Run `python -I orbitriskwindow.py EXAMPLE.json` and `python -B -m unittest -v`. Input uses CubicOrbit's array of outcome rows, initial profile, capacity, closed interval, risk tolerance and subdivision depth (0–10). Output includes exact rational risk polynomial, closed cells with status and risk enclosure, sampled exact equalities, unresolved length, and the inner/outer safe-set length. Four tests cover 1,200 direct weighted-path cases and nested classifications, an analytical cubic control, equality/tangency and degenerate intervals, and byte-exact isolated CLI output.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
