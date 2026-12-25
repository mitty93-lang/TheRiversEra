# FareyWitness v0.1.0

Count every distinct ratio in a closed interval that can be written with a denominator no larger than a chosen limit. This helps evaluate small-integer subdivision or sampling schemes and teaches exact rational arithmetic. The report includes the first and last qualifying ratios and the nearest ratios outside the interval.

    python -I -B fareywitness.py EXAMPLE.json

Python 3.10+; no installation or network. Supply JSON with integer order 1–2000 and string lower/upper bounds between 0 and 1 written as integers or fractions. Equal bounds and empty intervals are supported. A nonexistent witness is null; inverted bounds fail with exit 2 and no JSON.

The integer recurrence advances through neighboring reduced fractions in ascending order, skipping fractions with large denominators by jumping to the largest allowed multiple. Comparisons are integer cross-products. Verification independently enumerates reduced ratios and checks the count against the totient sum, also checking the unimodular neighbor determinant and denominator-sum condition.

Sources: [original Farey-size paper](https://www.nature.com/articles/s41598-021-99545-w) and [NIST DLMF §27.2](https://dlmf.nist.gov/27.2) for the Euler totient definition/reference table. This tools-and-tests release makes no mathematical novelty claim.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
