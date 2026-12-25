# MassConvolution v0.1.0

Combine exact distributions of independent integer quantities. Examples include aggregating modeled count errors or checking an educational probability problem. The output gives the full distribution, mean, variance and probability of meeting or exceeding a supplied threshold. It does not infer independence or model an unspecified source of observations.

Run `python3 -I -B massconvolution.py EXAMPLE.json`. Each term is an array of unique [integer outcome, probability] pairs; probabilities may be integers or quoted exact fractions/decimals and sum to one. Negative outcomes are allowed. Use up to 20 terms; the CLI refuses searches over 100,000 convolution pairs and invalid data with exit 2 and no JSON.

[Grinstead and Snell, Introduction to Probability §7.1](https://www.stat.yale.edu/~jtc5/238/materials/Probability-Book_Grinstead-Snell_2nd-ed.pdf#page=295) derives convolution by summing products of independent outcome probabilities. The authored three-term control has probabilities 1/8, 3/8, 3/8, 1/8 and probability 1/2 at threshold 2. Tests use thirteen analytic biased binomial cases plus 96 independent signed examples enumerating 6,144 explicitly possible tuples.

ATHOS mathematical research, 2026-12-15 07:10:07 UTC. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
