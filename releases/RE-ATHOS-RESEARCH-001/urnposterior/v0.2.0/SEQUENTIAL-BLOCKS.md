# ATHOS Sequential interval-observed block filtering
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

A finite classroom urn experiment can report several partial count
observations at successive blocks. This exact worksheet retains the
joint source/inventory posterior after each block, reports conditional
and combined probability along the sequence, and predicts the next
category including exhaustion. The first impossible block is identified
without inventing a posterior.

    python -B sequential_blocks.py sequential-example.json
    python -B -m unittest -v test_sequential_blocks test_block_observed test_block_predictive test_observed_inventory test_conditional_arrival

For each prior inventory, enumerate only block count vectors consistent
with the supplied category bounds; hypergeometric conditional weight
flows to the corresponding remaining inventory. Keep and merge joint
weights by source and remaining counts. The stage probability is total
surviving weight divided by incoming weight; multiply the final surviving
weight by the prior first-arrival observation probability. The first
block is cross-checked with the previously verified single-block solver.

Example conditional block probabilities 20/27 then 1/2, total joint
probability from original prior 1/9, source B posterior 1 and exhaustion
certain. 162 independent labeled-permutation sequence cases matched,
144+160+96+200 earlier cases retained, ten tests passed. Exact abstract
finite-count exercise; no wagering or physical use.

Previous exact 81,835-byte observed-block archive SHA256
c358bd1a31a743dd30e402c1a1e129c313c86bdfa281c85e6421a49d03c5eb1c
embedded intact; custom attribution license preserved. Private checkpoint.
