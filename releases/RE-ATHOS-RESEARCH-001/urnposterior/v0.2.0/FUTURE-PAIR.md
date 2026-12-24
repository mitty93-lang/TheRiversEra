# ATHOS exact two-block future counts
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

After conditioning a finite urn on the existing sequential interval
observations, compute the joint probability law of the number of
other-target draws in two successive future blocks. Both block lengths
are explicit. Exhaustion is represented by a separate unfilled count in
each block. The second distribution conditions on the first actual
draw count; it cannot be computed by independently multiplying the two
marginal distributions.

For each posterior inventory with total n and other count y, the first
block of k=min(h1,n) draws has hypergeometric probability
C(y,a)C(n-y,k-a)/C(n,k). The remaining other count is y-a and the remaining
total n-k. Apply the same formula for the second block of l=min(h2,n-k)
draws, weight by the exact posterior inventory mass, and sum over
inventories. The resulting joint law gives both marginal expectations,
cross-block covariance and probability both counts are positive. Source
posterior conditional on each count/unfilled outcome is included.

    python -B future_pair.py future-example.json
    python -B -m unittest -v

The bounded example has expected other counts 11/27 and 2/9,
and probability both counts are positive 2/27. Twelve tests passed,
including 128 independent labeled-permutation joint distribution
cases, and all earlier exact posterior tests. Abstract educational
finite urn mathematics only. Private checkpoint, parent ZIP preserved.
