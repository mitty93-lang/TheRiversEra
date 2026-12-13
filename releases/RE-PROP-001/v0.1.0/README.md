# RateSpan v0.1.0

**The Rivers Era · Statistical measurement · RE-PROP-001**

A count and sample size give a rate, but they do not say how precisely you estimated it. RateSpan reports Wilson and exact equal-tail binomial intervals for the same observations, including zero or all successes. It also calculates how many independent trials you need to meet a conservative Wilson full-width target. It runs entirely offline.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Run the examples

```sh
python ratespan.py interval 4 20 --confidence .90
python ratespan.py interval 2 20 --method wilson
python ratespan.py plan .10 --confidence .95
python -m unittest -q
```

Here `successes` names whichever event you are counting, including defects. Confidence and width are fractions: full width .10 corresponds to 10 percentage points from lower to upper. In planning, width is evaluated at the continuous worst case of 50%, not an assumption that this is your actual event rate. Wilson accepts up to 100 million trials; exact computation accepts up to 10,000. The default returns both intervals.

Use this worksheet when trials are independent with a shared binomial probability under your model. It does not adjust for clustered observations, badly selected samples, optional stopping, repeated comparisons or unequal sampling weights. The definition of exact is equal-tail inversion of the binomial distribution; its coverage may exceed the nominal confidence level because counts are discrete. Wilson uses normal-score inversion and is not labeled exact.

## Evidence

- The [NIST Engineering Statistics Handbook](https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm) gives four defective items out of 20 and a 90% exact interval. RateSpan yields 0.071353884 to 0.401028117. NIST's displayed endpoints are 0.071354 and 0.401029; both differences are under one millionth. Direct finite binomial sums independently verify the endpoints.
- [NIST Technical Note 2119](https://doi.org/10.6028/NIST.TN.2119) describes Wilson score inversion. The test suite checks the score equation with an independent back-substitution, exact edge outcomes, and width ordering.
- For 95% confidence and maximum Wilson full width .10, the conservative sample size is 381. Tests check all possible successes at that sample size and the continuous width at 380.

Python 3.10+; original code is MIT. Examples and checksums are included. Rebuild with `python package.py rebuilt.zip`.
