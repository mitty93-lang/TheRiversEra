# ParamOrbit v0.1.0

Find the exact lowest and highest first-shortfall probability when a single unknown orbital transition parameter stays fixed across at most two completed steps. OrbitLawSet compared a finite list of fixed laws; ParamOrbit covers a genuine continuum, limited to one scalar and an exactly solvable degree. It separately compares the wider model that can choose a different scalar for each step.

In the bundled two-step illustration, fixed risk is p(1−p). The exact maximum is **1/4 at the interior p=1/2**, whereas either endpoint has risk zero. Choosing the step parameters independently can reach **1** at p₁=1, p₂=0, a 3/4 increase in the upper risk bound. That comparison reselects once per step for the whole transition system; it does not permit different values in different states at the same step. These are declared synthetic probabilities and store values, not spacecraft reliability predictions.

## Mathematical scope

A state describes the profile and current stored integer joules. Every outcome specifies a destination, a signed energy draw, and an affine probability a+bp. In every profile row the affine functions must sum identically to one; endpoint tests enforce nonnegativity throughout the declared interval. Net surplus is clipped at capacity; a draw exceeding stored charge is an absorbing first shortfall. The store starts full; the model does not include flight qualification, rate limits within a step, or physical parameter fitting.

For two steps, propagate exact surviving-probability coefficients in the basis 1, p₁, p₂, p₁p₂. A trajectory's mass is a product of affine factors, so no squared term in either separate parameter can arise. One minus surviving mass is first-shortfall probability. Substituting p₁=p₂=p yields an exact quadratic whose extrema on the closed interval occur at endpoints or at the sole interior stationary point. Keeping p₁ and p₂ independent gives a bilinear function: holding either variable fixed makes the other affine, so a rectangle corner attains each extremum. This is not a general optimizer for more than two steps, higher polynomial degrees, uncertainty across multiple simultaneous parameters, or state-dependent parameter policies.

Primary reference for parametric Markov reachability: Sebastian Junges, Joost-Pieter Katoen, Guillermo A. Pérez, Tobias Winkler, *The complexity of reachability in parametric Markov decision processes*, Journal of Computer and System Sciences (2021), https://doi.org/10.1016/j.jcss.2021.02.006. The reference is background on parametric models; the energy-state construction, continuum witness, fixtures and code are original.

## Reproduce

Python 3.10+, standard library only. Run `python -I paramorbit.py EXAMPLE.json` and `python -B -m unittest -v`. An outcome row is `[origin,destination,net_draw_j,probability_intercept,probability_slope]`. The closed interval lies in [0,1], with a zero-, one- or two-step horizon. Outputs include coefficient arrays in ascending monomial order, exact attaining parameters, and the relaxation gap. Four tests include exact isolated CLI bytes, rejecting an unsupported horizon, validating a restricted interval, and a separate weighted-path enumeration and interpolation oracle over 2,025 cases, including degenerate intervals and rational endpoints.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
