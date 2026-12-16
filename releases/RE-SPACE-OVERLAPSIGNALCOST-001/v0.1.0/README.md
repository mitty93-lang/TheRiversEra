# OverlapSignalCost v0.1.0

Exact worst-case optional-work guarantees when up to two civilian orbital evidence acquisitions can return overlapping labels. The true profile stays fixed. Each test supplies a nonempty finite set of possible labels for each profile; after every observation the policy keeps every profile compatible with the realized history. The second test may depend on the first reported label. Each reachable branch pays the declared observation budget and the additive, profile-specific reserve burden at each hard checkpoint before the selected menu. A negative checkpoint cannot be offset by later margin.

The uncertainty model is a Cartesian product of possible per-test labels conditional on the fixed profile. The model gives no labels probabilities. Cross-test label correlations beyond the true profile are not encoded; ignoring genuine correlations can make the guarantee conservative. Test burdens are declared checkpoint traces, not an inferred signal. The model cannot infer timing, sensor accuracy, actual storage response, or flight readiness.

The reference run chooses the first listed label as a declared deterministic comparator, without treating it as the most likely label. The result also reports no test, all-label free accounting and all-label charged accounting. The solver tries stopping or each legal test, recurses on every compatible branch, and takes the minimum branch guarantee. Since the branch result is observed before the next choice and all possible histories are included, distinct legal descendants can attain their local optima without violating causality. A leaf reports its best feasible common menu. Infeasible is null, distinct from a zero-point feasible outcome.

In the synthetic witness, designated labels guarantee nine points with the declared charges. One profile can instead produce the other group's first label, making at least one selected route ambiguous; even the optimal robust policy guarantees zero at the same test budget, with or without charges. The no-test result is zero as well. Five packaged tests include independently enumerated complete policies and all admissible profile-label traces over 192 finite variations, the singleton equivalence control and invalid empty labels.

NASA Glenn's [historical ISS battery test report](https://ntrs.nasa.gov/citations/20050192330) motivates sunlight/eclipse reserve checkpoints. All rewards, measurements, costs, labels and reserve values in this package are synthetic. This package is a mathematical model, not an operational recommendation.

After extracting, run `python -B -I overlapsignalcost.py EXAMPLE.json` and `python -B -m unittest -v`. Standard library only.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
