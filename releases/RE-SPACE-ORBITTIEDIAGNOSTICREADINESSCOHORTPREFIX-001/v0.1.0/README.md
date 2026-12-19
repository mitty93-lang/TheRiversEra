# Account for an interrupted readiness cohort

A team may stop partway through its deterministic schedule and need an exact cost summary for cases already processed. This add-on reads the compact plan and gives aggregate first-source and second-source question counts for any prefix or contiguous window. It also reports the exact worst average price regret for that window under a shared unknown price. The established 10,000-case plan can be checked at its final case or in bulk without walking the case list.

The schedule's three proportional counters telescope: compute each floor at the requested prefix, subtract two prefixes for a window, and compare the two endpoint prices against the known-price baseline. That last maximum is exact because the regret is convex in the common price. This evaluates the realized window rather than asserting that the original schedule optimizes every possible interruption. The literal checker materializes small windows using individual case access and recomputes the same quantities independently.

Run python -m unittest -v. Adam Joseph Rivers, CEO and Founder, Synthicsoft Labs LLC. MIT.
