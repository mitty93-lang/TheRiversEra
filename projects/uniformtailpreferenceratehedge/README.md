# UniformTailPreferenceRateHedge v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

An operator may have to choose a qualifying reserve-plan process before learning the relative price of a question credit. The previous exact quote is 2 + 2r for preparing two options and asking, or 5 for preparing the middle plan and asking nothing. Both satisfy the same underlying preference-regret ceiling. This release minimizes an entirely different quantity: the additional cost of choosing early compared with the cheapest feasible quote if the price were already known.

If the price r is in [1,2], either fixed choice can be one unit more expensive than the price-informed choice. An equal mixture has worst expected excess cost 1/2. If r is instead in [0,2], assigning probability 3/4 to the cheaper-setup option and 1/4 to preparation alone minimizes worst expected excess cost at 3/4, down from 1 for the best fixed choice. Each realization still follows its own quote; the guarantee is expected cost at every rate, not a hard bill limit or a benefit from observing the rate before choice.

For any fixed mixture, expected quote is affine in r and the cheapest allowed quote is the pointwise minimum of affine lines, hence concave. Their difference is convex, so the worst regret on a closed interval occurs at one of its endpoints. The two endpoint inequalities and the weight-sum constraint admit an optimal basic feasible solution supported on at most two modes: with k positive weights and positive regret there are k + 1 free variables, but only normalization and two endpoint constraints can be active, so a vertex has k at most 2. At zero regret, every positively weighted mode must have zero regret at both endpoints and a pure minimizer exists. Along a pair, minimize the maximum of two affine functions of weight by checking the endpoints or where they tie. An independent exact LP oracle solves active constraint systems over both endpoints and each literal envelope knot, covering 28 finite fixtures. No random dispatch or real payment is performed.

Run `python -m unittest -v` or `python tail_preference_rate_hedge.py`. MIT. [Exact exchange-rate predecessor](https://github.com/mitty93-lang/TheRiversEra/tree/b7edcb4811d6786efea6b2b700ae5f4c51300bca/releases/RE-ATHOS-UNIFORMTAILPREFERENCEEXCHANGE-001/v0.1.0).

[Download immutable ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/1acadec8a250fe0568aa8b4a5008b1e4d7e097bb/releases/RE-ATHOS-UNIFORMTAILPREFERENCERATEHEDGE-001/UniformTailPreferenceRateHedge-v0.1.0.zip).
