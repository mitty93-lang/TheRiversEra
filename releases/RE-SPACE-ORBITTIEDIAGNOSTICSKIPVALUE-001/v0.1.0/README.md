# OrbitTieDiagnosticSkipValue v0.1.0
DiagnosticOrderValue showed that adaptive ordering can beat a fixed global order with early stop but no skip. This release tests an intermediate protocol: use a fixed order but permit irrevocably skipping tests at zero cost. Executed tests still follow their relative order. This is not permission to revisit a skipped diagnostic.

For a compatible calendar set, remaining ordered menu, and remaining fee budget, an operator may stop, run the next diagnostic, or skip it. Only the fully adaptive solver can choose arbitrary next tests without consuming those passed. In a fixed-skips solver, skipping removes the first test and changes no calendar information or budget; running it pays its fee and takes the worst possible continuation. Minimizing over all preset permutations gives the exact best preset protocol. Early stopping remains allowed in every comparator.

In the earlier four-calendar example, split A/B from C/D, then order 'isolate A' before 'isolate C'. In the left branch run the A test and dispatch. In the right branch skip the A test and run C. Under the same two-unit cap, fully adaptive and fixed-with-skips both score 3. Fixed-without-skips scores 9. This isolates the value of declining a test from the value of arbitrary reordering in this fixture; it does not prove equality generally.

Run python -B -m unittest -v test_diagnostic_skip.py. The independent literal oracle jumps over any skipped prefix and exhausts decision trees and fixed permutations over 70 fixtures. MIT. Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
