# Scan only the number of mixed readiness plans

The previous exact solver considered every possible pair of pure-plan counts. The new solver loops once over the number of mixed plans. At that fixed count, the feasible aggregate first-source counts occupy translated integer intervals. Their endpoints form arithmetic progressions. We can jump directly to the translations touching or immediately bordering the regret crossing instead of scanning every pure-plan split. In the worked 10,000-case cohort, exact worst average excess cost remains 1.8 units.

The mixed-plan count fixes the total number of questions. The objective in aggregate first-source count is therefore the maximum of two affine functions. A closest integer on either side of its crossing suffices when slopes differ in sign; the overall extremes cover monotonically increasing or decreasing objectives, and equal-price intervals. Floors of the translated endpoints locate those nearest candidate intervals exactly. This uses a constant number of candidates per mixed count, with rational and integer arithmetic. The test compares against the earlier exhaustive type-count scan; this is synthetic readiness planning only.

Run python -m unittest -v. Adam Joseph Rivers, CEO and Founder, Synthicsoft Labs LLC. MIT.
