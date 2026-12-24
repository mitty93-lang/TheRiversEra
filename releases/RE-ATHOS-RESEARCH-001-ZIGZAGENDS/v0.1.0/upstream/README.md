# ZigzagWitness v0.1.0

Count permutations whose adjacent values alternate up and down, then retrieve the one at any exact lexicographic index. Useful for combinatorics labs and small-case validation of ranking and sampling algorithms without storing every order.

    python -I -B zigzagwitness.py EXAMPLE.json

Use Python 3.10+, no dependencies. JSON fields are size (1–128), direction ("up" or "down" for the first comparison), and zero-based index. Output includes the count by first value, total, and selected order. Huge counts are exact JSON integer digits; use a big-integer JSON reader. For size 6 there are 61 up-first orders, so index 61 exits with code 2 and no JSON.

The count table uses suffix sums after reflecting unused ranks. Retrieval skips whole first-value branches until the requested index falls inside one. [NIST DLMF equation 4.19.5](https://dlmf.nist.gov/4.19.E5) gives the independent secant-series coefficients. The even count identity follows by splitting a 2m-item up-first order at its maximum: the maximum is at an even position, dividing two smaller alternating orders. The full alternating-series relation is discussed in [Richard Stanley's survey](https://math.mit.edu/~rstan/papers/altperm.pdf).

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
