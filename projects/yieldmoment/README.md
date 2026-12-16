# YieldMoment

YieldBounds uses common single-trial herald acceptance without dependence information. YieldMoment adds a measured or assumed common pair-joint probability and returns the exact restricted interval for a first-round count target. This is a quantitative robustness check for finite simulated distillation, not a hardware validation, and does not establish independence even when the pair-joint equals the marginal squared.

The count distribution obeys normalization, E[S]=np and E[S(S−1)]=n(n−1)q. Linear objectives on this bounded simplex section attain an extreme point with support at most three: otherwise a nontrivial null perturbation preserves all three constraints in both directions. For each triple the expected Lagrange basis polynomials give the unique weights. Reject negative masses. Any count distribution retaining the moments has an attaining joint witness by uniformly choosing a subset conditional on count, giving every individual and pair the supplied probabilities. Thus both endpoints are sharp.

Run `python -I -B yieldmoment.py EXAMPLE.json`. Impossible moment combinations exit 2. Independent tests enumerate all quarter-grid count distributions for three trials, replay moments, and compare against an analytically solved full feasible family at pairwise independence.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
