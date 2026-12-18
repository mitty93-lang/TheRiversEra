# UniformTailPreferenceQuoteTolerance v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

How much excess cost must a planner tolerate to obtain a promised chance of a good quote? The preceding report solved the opposite problem: given a tolerance, find the best worst-rate probability. This one computes the smallest exact tolerance for a promised probability while the exchange rate remains unknown.

For quotes 4r, 1 + r and 4 on rates [0,4], a probability of one-third is possible with zero excess tolerance. Raising the promise to one-half requires accepting one unit of excess cost. At that same tolerance the middle quote alone works for every rate, so the optimum jumps directly to certainty. For the original two-quote fixture 2 + 2r versus 5 on rates [1,2], one-half needs zero excess tolerance, but 51 percent requires one unit and permits certainty. No probabilistic dispatch, bill or purchase is actually executed.

A target confidence g means a cover by at most floor(1/g) quote intervals, by the predecessor's exact 1/k confidence certificate. For any subset of those quotes, the smallest workable tolerance is its cheapest quote minus the full menu's cheapest quote, maximized over rates. Between all quote-line crossings both envelopes are affine, so the maximum occurs at one endpoint or crossing; there are finitely many candidate differences. Coverage is monotone in tolerance, so an exact binary search over these differences suffices. The independent oracle instead enumerates all size-feasible quote subsets and directly maximizes the selected and full envelope gap at their rational knots. Two unit tests cover 80 independent fixture/rate/confidence combinations and exact example discontinuities.

Run `python -m unittest -v` or `python tail_preference_quote_tolerance.py`. MIT. [Exact forward confidence predecessor](https://github.com/mitty93-lang/TheRiversEra/tree/d312a42f8c812f809ff8c211d6a43f3e8686abcc/releases/RE-ATHOS-UNIFORMTAILPREFERENCEQUOTECOVERAGE-001/v0.1.0).

[Download immutable ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/a7928f00356192a81ed813b355737fc6b848679a/releases/RE-ATHOS-UNIFORMTAILPREFERENCEQUOTETOLERANCE-001/UniformTailPreferenceQuoteTolerance-v0.1.0.zip).
