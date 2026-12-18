# UniformTailPreferenceQuoteCoverage v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

A low average excess quote does not tell you how often the actual quote will be close to the cheapest one. Here the choice of a feasible reserve-plan quote is randomized before the exchange rate is known. For every possible rate in an interval, a quote is acceptable if its realized excess cost is at most a stated tolerance. We maximize the lowest probability of acceptable realized cost over those rates. This is distinct from the earlier expected-cost guarantee.

With the previous synthetic quotes 2 + 2r and 5 and rates [1,2], the best worst-rate probability of exact cheapest cost is 1/2. An equal mix reaches it: one quote wins at each end and both tie at 3/2. If one unit of excess cost is acceptable, a fixed quote achieves probability one. A three-quote example (4r, 1 + r, 4), tolerance 1/4 and rates [0,4] has exact maximum 1/3. Checking only the two ends would miss an interval where the middle quote is needed.

Each quote is acceptable where it is no more than tolerance above every other quote. Intersecting those affine inequalities gives a closed interval (possibly empty or a singleton). Evaluate all interval endpoints and one midpoint between consecutive endpoints; these probes cover every distinct acceptable-mode set. For the leftmost uncovered probe take the interval reaching farthest right, then repeat. Equal probability over the selected intervals guarantees at least 1/k, where k intervals are selected. Each chosen leftmost probe witnesses a rate: no quote interval can cover two such witnesses since the greedy endpoint was the farthest attainable from the earlier probe. Any mixture therefore spends at most total probability one across the k separate witness rates and must achieve at most 1/k at some rate. Exact equality follows. Independently enumerate every subset of quotes on literal affine-crossing probes and verify both lower and upper certificates on 64 configurations.

Run `python -m unittest -v` or `python tail_preference_quote_coverage.py`. MIT. [Exact expected-cost predecessor](https://github.com/mitty93-lang/TheRiversEra/tree/1acadec8a250fe0568aa8b4a5008b1e4d7e097bb/releases/RE-ATHOS-UNIFORMTAILPREFERENCERATEHEDGE-001/v0.1.0). Synthetic formal model; no budget or random action is actually executed.

[Download immutable ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/d312a42f8c812f809ff8c211d6a43f3e8686abcc/releases/RE-ATHOS-UNIFORMTAILPREFERENCEQUOTECOVERAGE-001/UniformTailPreferenceQuoteCoverage-v0.1.0.zip).
