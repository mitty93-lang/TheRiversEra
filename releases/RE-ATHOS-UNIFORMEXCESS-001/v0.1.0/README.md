# UniformExcess v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC · MIT

For a hypothetical sum of independent uniform energy-budget contributors, quantify how often a declared margin is exceeded and by how much. This carries the prior private UniformThreshold CDF forward and adds exact expected excess E[(S−t)+] and the conditional mean above threshold. It does not use or estimate real uncertainty distributions.

Reflect each component about its upper endpoint. The reflected sum R = sum(upper)−S has independent uniforms on [0,width]. Then E[(S−t)+] is the integral from zero to sum(upper)−t of the CDF of R. Integrating each truncated-simplex inclusion-exclusion term replaces power n and n! by n+1 and (n+1)!. The conditional mean divides expected excess by strict exceedance probability when positive. Outside support the answer is exactly zero or mean minus threshold. Exact fractions are used throughout. Dimension capped at twelve; the model assumes the marginal uniform laws and independence, not distribution robustness.

With three declared independent unit uniforms and threshold 2, exceedance probability is 1/6, expected excess 1/24, and conditional excess 1/4. Independent two-input oracle integrates each piecewise-quadratic slice by exact Simpson quadrature over its true kink intervals: 2,052 exact comparisons. Isolated CLI checks the three-input result. No hardware, operations or estimated field claims.
