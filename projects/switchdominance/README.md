# SwitchDominance — robust threshold research

Threshold decisions in the synthetic SwitchHoldout assistive-input programme incur different losses for an unwanted preview and a missed intent. SwitchDominance takes two fixed synthetic score histograms, two error costs, and an interval for the unknown intent fraction; it computes the minimum worst-case loss over randomized choices of thresholds. It is not a proposal to randomize actual user confirmations. No signal collection, device integration or clinical claim.

Each row contains [integer score, noise count, intent count]. Scores at or above the selected threshold flag intent. A null threshold never flags. The reported probability applies to threshold B (otherwise threshold A). Costs and priors accept exact rational strings. This treats class-conditional empirical error frequencies as fixed, is not a confidence interval, and assumes the same threshold distribution regardless of the unobserved intent and prior.

For each threshold, expected loss is affine in the prior, so only the two prior endpoints matter. Randomization gives the convex hull of the two-coordinate endpoint loss points. An interior point cannot improve while moving a little southwest; an optimum is therefore on the boundary, or the hull has no interior. Each hull edge joins two threshold points. Along an edge, the maximum of two affine losses is minimized at an endpoint or where the losses cross. Testing all pairs thus finds an exact optimum without building the hull. In the example, where scores carry no information, best deterministic worst loss is 41/50 and randomization reduces it to 1/2. The output is a mathematical witness, not an operational instruction.

Run `python -I -B switchdominance.py EXAMPLE.json`. Invalid empty classes exit 2. Source programme: SwitchHoldout.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
