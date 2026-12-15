# MedianInterval v0.1.0

Find the complete interval of weighted medians for saved values, instead of silently choosing one median when many tie. The report gives both endpoints, their midpoint, total weight and minimum sum of weighted absolute differences. It can be used for offline robust summaries and checks of optimization exercises. It does not select or validate the weights.

Run `python3 -I -B medianinterval.py EXAMPLE.json`. Supply [value,weight] pairs as exact integers or quoted rationals. Weights must be nonnegative; at least one must be positive. Invalid input exits 2 without JSON. Identical values are grouped, and zero-weight records do not affect the result.

The [BIPM Weighted Medians report](https://www.bipm.org/documents/20126/27085544/bipm%20publication-ID-390.pdf/2c5bcd36-5507-01c6-f2e7-0b5b566ed598#page=2) introduces the absolute-deviation objective. The slope between adjacent values equals weight below minus weight above, so crossing half the weight finds the minimum or the full flat interval. The authored control yields [4,6] and loss 8. An independent direct-loss oracle checks 250 seeded datasets, evaluating every half-integer in each test domain rather than using cumulative weights.

ATHOS public mathematical research, 2026-12-15 09:40:07 UTC. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
