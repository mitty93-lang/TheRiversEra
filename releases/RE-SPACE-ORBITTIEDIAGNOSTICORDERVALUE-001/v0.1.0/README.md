# OrbitTieDiagnosticOrderValue v0.1.0
SequentialCalendarChecks allowed the next diagnostic to depend on earlier outcomes. This successor measures the cost of precommitting to a global diagnostic order. Under both rules the planner may dispatch early, while the fixed rule must execute the next listed diagnostic if it continues, and cannot skip it for free. A rule that permits arbitrary skipping is a different comparator.

A state retains compatible calendars, remaining tests and free fee budget. Dispatch selects the least expensive worst-calendar cycle. Taking a test adds its fee to the worst feasible continuation. Adaptive execution considers every available test; fixed-order execution considers the next test only. Enumerate the global orders to find the best precommitted plan. Induction on remaining tests yields exact values in both models.

Toy: four calendars have matching cycles costing 1, with nonmatching cycles costing 9. Three unit-price tests split A/B from C/D, isolate A, or isolate C. A budget of two allows the adaptive policy to split first and select the second test according to the branch, achieving a worst total of 3. Every fixed order misses a needed distinction on at least one branch within that budget, so its best value is 9. Both may stop early; the result is not just comparison against a forced two-test schedule.

Run python -B -m unittest -v test_diagnostic_order.py. The independent oracle enumerates full policies and every fixed permutation across 80 cases. Costs are synthetic. MIT. Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
