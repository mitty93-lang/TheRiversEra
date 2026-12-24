# Exact posterior ordinal target arrival
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

After finite classroom urn observations including count-interval blocks,
one may ask when the next target of a specified ordinal arrives. This
worksheet uses the exact posterior inventory from the existing sequential
filter. It distinguishes arrival within a requested horizon, posterior
inventory having too few targets to ever reach the ordinal, and
sufficient inventory with arrival still pending beyond that horizon.

    python -B ordinal_arrival.py ordinal-example.json

For an inventory of N remaining objects with Y target objects, their
positions are uniformly distributed over the C(N,Y) possible position
sets. The probability of the k-th target on draw t is exactly
C(t-1,k-1)*C(N-t,Y-k)/C(N,Y). This law is mixed over the prior
posterior inventory, retaining source-conditioned probabilities for
each outcome. An independent hypergeometric tail verifies the cumulative
arrival identity and total probability mass is checked exactly.

The example's first future target within two draws has probability 5/9,
with 4/9 posterior probability of insufficient target inventory and
zero remaining pending mass. Conditional mean arrival is 19/15 draws.
Higher ordinals and zero-length horizons are supported, subject to a
bounded exact arithmetic workload. No extrapolation beyond the
finite mathematical urn model.

120 independent labeled-permutation worksheet cases match the exact
distribution, conditional source probabilities and normalization,
including insufficient and pending outcomes. All fourteen regression
tests passed. Prior exact conditional arrival and future block source,
licensing and evidence are retained.

    python -B -m unittest -v
