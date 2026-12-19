# Turn aggregate readiness plans into an executable case list

The exact cohort solver returns total question counts and counts of case types. This tool turns that compact result into a schedule with direct access to any index, without building the entire list. On the established 10,000-case benchmark, the same exact normalized regret of 1.8 is preserved. Each returned case still meets its own readiness certificate and source caps.

Nested proportional counters spread first-only, second-only, and mixed cases. The first-only count in every prefix differs from its ideal proportion by less than one; second-only and mixed counts differ by less than two. Within the mixed subsequence another proportional counter assigns the required first-source questions with prefix discrepancy less than one. It uses at most two adjacent integer mixed allocations, both within their allowable interval. The tests reconstruct each case, verify its certificate, check aggregate equality with the exact underlying plan, and check all prefix bounds. These are schedule-realization bounds, not an optimization of prefix regret.

Run python -m unittest -v. Adam Joseph Rivers, CEO and Founder, Synthicsoft Labs LLC. MIT.
