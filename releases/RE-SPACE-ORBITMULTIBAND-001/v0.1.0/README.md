# OrbitMultiBand v0.1.0

Exact second-moment feasibility for a globally shared parameter supported on up to eight disjoint closed bands in [0,1]. A mass is stipulated for each band and one global mean is declared. No underlying continuous density is assumed. The solution is a continuum bound with explicit atomic witnesses and can optionally realize any second moment in the sharp interval. It does not estimate support or masses from data and makes no empirical, hardware or operations claim.

Write each conditional band mean as x_i, within [a_i,b_i], with prescribed mass w_i. The feasible global mean interval is the weighted sum of the two endpoint vectors. Conditional Jensen yields the minimum second moment by minimizing the weighted sum of x_i squared at fixed weighted mean. Find the scalar level lambda so the weighted sum of clamp(lambda,a_i,b_i) equals that mean. The weighted clamp function is continuous and linear between known rational breakpoints; solve exactly on the containing segment. To prove optimality, expand the squared difference from the clamped solution x*: the linear difference is 2 times the sum of w_i(x_i-x*_i)(x*_i-lambda), which is nonnegative by clamping, because the global weighted-mean difference vanishes. The remaining squared difference is also nonnegative. Point masses at the conditional means attain the bound.

For the maximum, the secant inequality P²≤(a_i+b_i)P-a_i b_i is exact for an endpoint mixture in each band. Maximizing the resulting linear objective over the allowable conditional means is a fractional allocation problem. Allocate the surplus unconditional mean to largest slopes a_i+b_i first up to each weighted width. Any allocation that leaves a higher slope unfilled while a lower slope has received surplus can be improved by exchanging an equal amount. Therefore the greedy allocation is sharp. Mixing the two witness laws leaves band mass and mean fixed and realizes any intermediate second moment. Empty bands and singleton support are handled without division by zero.

Synthetic three-band example with masses 1/4,1/2,1/4 gives the exact interval [59/200,19/50] at mean 1/2 and constructs a law of second moment 1/3. Independent finite-grid vertex enumeration with witness nodes verifies all exact outputs and support constraints in 390 generated cases. Every occupied band needs an atom, and one global mean allows at most one extra at a finite-grid vertex. The exact continuum proof, not the sampled grid, establishes sharpness. Five tests include infeasibility, degeneracy and isolated golden output.

Context: Rajendra Bhatia and Chandler Davis, [A Better Bound on the Variance](https://doi.org/10.1080/00029890.2000.12005203), 2000. The piecewise clamping and multi-band proof above are self-contained.

Run `python -B -I orbitmultiband.py EXAMPLE.json` and `python -B -m unittest -v` after extraction.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Original MIT release.
