# TriBandProof v0.1.0

Solve an exact linear system whose matrix has only three diagonals, and verify its residual against the input. Use this offline to check numerical-analysis examples and regression cases without rounding.

Run `python3 -I -B tribandproof.py EXAMPLE.json`. Supply the lower/diagonal/upper bands and right side as arrays of exact integers or quoted rational numbers. Up to 200 rows are accepted. A matrix outside strict row diagonal dominance is rejected with exit 2 and no JSON, even if it might be solvable by some other method.

The [University of Padova numerical methods notes](https://www.dmsa.unipd.it/~berga/Teaching/NMDE/nsodes.pdf#page=70) describe the Thomas elimination method. This implementation uses exact fractions and validates strict row dominance before nonpivoting elimination. The authored three-row case returns [1,2,3] with zero residual. An independent dense matrix multiplication oracle constructs 150 right sides from known rational solutions and checks exact recovery.

ATHOS public mathematical research, 2026-12-15 11:40:07 UTC. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
