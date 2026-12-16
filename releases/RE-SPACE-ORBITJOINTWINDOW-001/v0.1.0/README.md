# OrbitJointWindow v0.1.0

Certify the common scalar parameter range where two to four declared civilian orbital-storage shortfall models all meet their respective tolerances. Each model gives the exact probability of a first shortfall over at most three transitions, with a fixed shared scalar parameter. The models may express independent requirements on the same design parameter, not necessarily joint events on a single probability space. No independence assumption, probability of their intersection, physical readiness, or flight recommendation is inferred.

For each model subtract its cap from its first-shortfall polynomial. Convert each resulting polynomial to a degree-three Bernstein representation on the same exact rational interval; its values are bounded by the least and greatest coefficients. If every maximum is nonpositive, the whole interval meets all caps. If one minimum is strictly positive, or if the minimum Bernstein coefficient of the sum of any two excess polynomials is strictly positive, the interval contains no common feasible point. To see the pair rule, a point satisfying both caps would give nonpositive sum. A positive sum certificate can be decisive even when neither individual excess is uniformly positive. The witness is the one or two named models used for elimination. Subdivide any other cell up to the specified depth; unresolved cells are not called feasible, infeasible, or roots. Degree, depth and count are bounded. Only individual and equally weighted pair sums are checked; the certificate need not resolve all infeasibility. Safe-cell length and safe-plus-unresolved length enclose the feasible length; they are not probabilities. Closed-cell endpoints can be shared and do not affect length.

For a synthetic example, let the two first-shortfall probabilities be p and 1-p. A cap of 2/5 is attainable by each separately, but cannot hold for both at any p. Their excess polynomials sum to exactly 1/5, certifying exclusion for the entire range without subdivision. With caps of 3/4, the actual shared interval is [1/4,3/4]; the tests check a certified length enclosure rather than assigning ambiguous boundary cells a status.

Independent weighted path expansion checks 576 pairs of models and two depths, comparing direct rational values to all tested enclosures and witnesses. The exact sample, boundary singleton, known common interval, invalid input, packaged CLI, and deterministic source archive are checked.

Method reference: Mourrain, Rouillier and Roy, [The Bernstein Basis and Real Root Isolation](https://library.slmath.org/books/Book52/files/24roy.pdf). This implementation uses their polynomial basis and subdivision methodology, not general root isolation. All fixtures are declared synthetic.

Run `python -B -I orbitjointwindow.py EXAMPLE.json` and `python -B -m unittest -v` after extracting the archive. Standard library only.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
