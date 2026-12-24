# ATHOS Interval-observed block inventory posterior
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

After a first-target observation, a classroom urn experiment records only
minimum and maximum category counts for a subsequent block of draws. The
worksheet incorporates that incomplete observation, updates source urn
probabilities, provides the joint inventory remaining after the block,
and computes each category's next-draw probability including exhaustion.

    python -B block_observed.py observed-block-example.json
    python -B -m unittest -v test_block_observed test_block_predictive test_observed_inventory test_conditional_arrival

For each original posterior state and eligible count vector, weight the
exact hypergeometric outcome by the posterior probability, subtract the
drawn counts, and condition the aggregated joint remaining distribution on
the total observed mass. Verify the mass against the previous exact
predictive block law. Empty evidence holds; invalid bounds reject.

Example: observing at least one other-target in two completed draws has
probability 20/27 conditional on the initial first-target observation.
Combined probability is 2/9; sources A and B each have posterior 1/2.
The next draw has probabilities other 1/5, neither 3/10, unfilled 1/2,
first zero. 144 independent labeled-permutation cases and all 416 previous
cases passed; eight tests. Abstract finite classroom probability only.

Prior exact 58,080-byte archive SHA256
0acf636764fd6def40c8db2d3d06a5c5397d6b7fb8f1cee1c408d464a84b3c64
embedded intact; new first-party custom attribution license preserved.
Private checkpoint pending separate publication review.
