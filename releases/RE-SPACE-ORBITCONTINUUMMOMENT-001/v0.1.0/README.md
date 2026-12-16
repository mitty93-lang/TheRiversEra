# OrbitContinuumMoment v0.1.0

Sharp expected first-shortfall risk over all probability laws on [0,1] with two declared raw moments. One shared transition parameter is drawn once per synthetic trajectory, then held fixed. The underlying conditional risk is a polynomial of degree at most three, as supplied by the exact normalized affine shortfall model. Unlike the preceding finite-support studies, no finite support is assumed. The small extremal laws are outputs of the proof, not discretization of the uncertainty set.

Let m=E[P], v=E[P²] and u=E[P³]. Feasibility is exactly 0≤m≤1 and m²≤v≤m. For 0<m<1, set a=v/m and b=(m-v)/(1-m). Nonnegativity of P(P-a)² gives u≥v²/m. Nonnegativity of (1-P)(P-b)² gives u≤v-(m-v)²/(1-m). The lower witness has points 0 and a, with weight m/a at a. The upper witness has points b and 1, with weight (m-b)/(1-b) at 1. The moment inequalities make the weights nonnegative; substitution verifies both moments and equality in the corresponding bound. This establishes both necessity and sufficiency of the moment feasibility check, including deterministic endpoint laws handled separately. Linear mixing of witnesses preserves the two raw moments and fills the attained third-moment interval.

Expected cubic shortfall probability is affine in u once m and v are fixed. Select the appropriate endpoints by the sign of the cubic coefficient. Synthetic conditional risk p²(1-p), m=1/2, v=1/3: sharp third moment [2/9,5/18], sharp risk [1/18,1/9]. Both come with exact rational witness laws. Independent qualification uses a finite-support linear candidate oracle containing the analytic witness points, and direct rational path expansion, over 280 representative cases. This check is corroborative; continuum sharpness relies on the nonnegative-polynomial inequalities, not a sampled or finite solver.

Broader reference: S. Karlin and W. Studden, Tchebycheff Systems: With Applications in Analysis and Statistics, Interscience, 1966. The proof above is self-contained. All case inputs are synthetic, valid on the unit interval; no fitting of actual parameter distributions, fourth-or-higher-order continuation, hardware, or operation inference.

Run `python -B -I orbitcontinuummoment.py EXAMPLE.json` and `python -B -m unittest -v` after extraction. Standard library only.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Original MIT release.
