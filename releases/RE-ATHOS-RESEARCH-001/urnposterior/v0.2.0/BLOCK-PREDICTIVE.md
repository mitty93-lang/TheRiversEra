# ATHOS Exact Block Predictive Distribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

Given an earlier count observation and the first appearance of a designated
group in a finite classroom urn, predict the joint counts in a future block
of draws without replacement and the posterior source probability for each
possible observed block. If fewer balls remain than the requested block,
the output explicitly records unfilled draws.

    python -B block_predictive.py block-example.json
    python -B -m unittest -v test_block_predictive test_observed_inventory test_conditional_arrival

For each posterior inventory (x,y,z), remaining total n, draw count
k=min(n,h), a block (a,b,c) with a+b+c=k has conditional probability
C(x,a)C(y,b)C(z,c)/C(n,k). Multiply by that inventory's exact posterior
weight then sum over inventory states. Source conditional probabilities
divide the joint source/count weight by that block's marginal probability.
All inputs and outputs are exact finite-count rational arithmetic; no
wagering, physical or behavioral model. One-step prediction agrees with the
prior verified inventory model; probabilities normalize and expected total
including unfilled draws equals requested block size.

In the example, two subsequent draws include an other-target ball with
probability 20/27; expected counts first 10/27, other 22/27, neither 22/27,
unfilled 0. 160 independent labeled-permutation block cases, 96 retained
posterior cases and 200 remaining-wait cases passed, six tests overall.

The exact prior observed-inventory package (39401 bytes SHA-256
3c5f71c292e90329d2ca25d67eed1924a59a9f5ad0e4fb24ebca92e9b9709d13) is
embedded intact. Attribution license applies to new first-party work.
Private mathematical checkpoint pending separate publication review.
