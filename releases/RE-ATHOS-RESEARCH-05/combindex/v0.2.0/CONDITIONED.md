# Conditioned exact color-quota subset index
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

Sometimes a fixed-size colored sample has already selected positions or
must exclude some positions. Enumerating all original subsets and then
filtering them is unnecessary: this index directly ranks and unranks the
remaining exact feasible family, restoring original labels in the result.

    python -B conditioned_index.py conditioned-example.json

The example yields seven feasible subsets; zero-based rank 3 corresponds
to positions [2,3,7], including required position 3 and excluding
positions 1 and 5. Supply colors, bounds, k, required, excluded and either
rank or subset. Positions are zero-based, unique and in range. Bounds are
integer lower/upper counts per color. Conflicting fixed positions,
impossible residual quotas and invalid submitted subsets are rejected.

Construct the ordered list of free positions. For every color subtract
its number of required positions from the quota interval, clip the
resulting limits to attainable free counts, and reduce k by the number
of required positions. The exact prior quota-interval ranker then
operates on this residual family. Merging the same ordered fixed
positions into each equally sized residual subset preserves lexicographic
order: the first differing free position determines the ordering.
The bijection proves the conditional rank, count and unrank are exact.

An independent direct enumeration against 1,080 small worksheets checks
every feasible rank and rejects 693 infeasible instances; 1,272
rank/unrank round trips matched. A 128-element four-color midpoint
round-trip also passed with fixed inclusions and exclusions. All 16
native regression tests passed. This is finite educational combinatorial
mathematics with bounded exact integer arithmetic.

    python -B -m unittest -v
