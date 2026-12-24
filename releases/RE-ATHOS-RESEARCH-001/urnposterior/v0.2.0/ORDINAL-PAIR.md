# Joint posterior two-ordinal target arrivals
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

After sequential observation of a finite classroom urn, the earlier
ordinal worksheet estimates the time of one future target occurrence.
This extension provides the exact ordered pair law of two specified
target occurrences. It distinguishes both arrived, first/second pending,
or insufficient remaining target inventory for either ordinal. Source
posteriors and conditional gap statistics accompany the joint outcomes.

    python -B ordinal_pair.py ordinal-pair-example.json

For remaining inventory N with Y target objects and requested ordinal
pair k<l, the probability that k-th and l-th target positions are i<j
is C(i-1,k-1) C(j-i-1,l-k-1) C(N-j,Y-l)/C(N,Y). The three factors count
target positions before, between, and after the two fixed positions.
The solver mixes this distribution over the existing sequential
inventory posterior, tracks partial arrivals and insufficient inventory
separately, checks mass, and projects both marginal distributions
against the earlier single-ordinal worksheet.

The example’s first and second target are both observed within two
draws with probability 2/27, yielding conditional gap one and conditional
covariance zero. Insufficient-first inventory has probability 4/9;
insufficient-second states are explicitly separated from waiting.
For every state the source posterior is reported.

Independent labeled permutation enumeration matched 120 exact joint
worksheet cases, including finite horizons, impossible inventory and
both marginal projections. Sixteen native tests passed. This is
educational finite probability mathematics, using bounded exact
rational arithmetic.

    python -B -m unittest -v
