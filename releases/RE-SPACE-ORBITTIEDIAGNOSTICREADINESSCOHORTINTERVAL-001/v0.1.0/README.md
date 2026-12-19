# Compress the whole readiness cohort into intervals

The earlier exact cohort solver retained all nondominated aggregate count pairs. The same optimum can be found by counting first-only, second-only and mixed cases. For the four-case benchmark the regret is exactly 2.125; for 400 cases it reaches the fractional lower bound 1.8. This calculation does not create or execute schedules outside the model.

For fixed counts of the three types, each mixed case allows an integer interval of first-source questions. Repeated sums of that interval give every integer from the sum of the lower endpoints through the sum of the upper endpoints. Their aggregate total questions stay fixed, so worst regret is the maximum of two affine functions of the aggregate first count. Check the interval endpoints and the two adjacent integers at their crossing. Every retained aggregate is realizable: begin at all lower counts and assign remaining increments within each case's headroom. This visits a quadratic number of type-count pairs in cohort size, with no loop over source capacities within each pair. The independent prior frontier solver verifies exact regret and tie-breaking aggregate counts.

Run python -m unittest -v. Adam Joseph Rivers, CEO and Founder, Synthicsoft Labs LLC. MIT.
