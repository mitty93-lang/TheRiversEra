# OrbitMomentBand v0.1.0

Sharp expected first-shortfall risk with a fixed per-trajectory transition parameter drawn from a declared finite support. The second raw moment is fixed, but the first moment is only known to lie in a closed band. This is not equivalent to solving the sharp expectation at the two endpoints alone: admissible extremal laws can realize a mean strictly between them. Conditional shortfall risk uses the earlier exact finite affine transition model at up to three steps. Support and moments are stipulated, not inferred; no flight, equipment, empirical or continuous-support qualification.

The feasible law set is a compact polytope with total mass and second moment equalities, plus two inequalities for the first moment. At any extreme law with strict interior mean, more than two positive coordinates permit a nonzero homogeneous perturbation preserving the equalities; small steps of either sign keep the band slack. At an active mean bound, more than three positive coordinates likewise permit a perturbation preserving all three moments. The two classes of extreme laws are therefore covered by checking all singleton/pair weights under fixed second moment, and all triple weights at either mean bound. Pair weights follow from the fixed second moment; triples follow by evaluating the Lagrange basis polynomials under the mass and moments. Candidates are checked for all constraints. Linear extrema are attained and explicit witnesses returned; valid inputs can still be infeasible on the supplied finite support.

For synthetic p squared times (1-p), support {0,1/2,1}, fixed second raw moment 1/4 and mean band [1/4,11/20], the attained expected risk runs from zero at the active lower mean bound to 1/8 at the strictly interior mean 1/2. Narrowing the mean band to [3/10,2/5] gives sharp [1/40,3/40]. The separate oracle solves the one-dimensional mass fiber on three support points analytically and expands independent weighted paths, including impossible fibers, across 600 exact fixtures. Five tests include isolated CLI and input handling.

Broader theory: G. Winkler, [Extreme Points of Moment Sets](https://pubsonline.informs.org/doi/abs/10.1287/moor.13.4.581), 1988. The finite active-set proof above is self-contained.

Run `python -B -I orbitmomentband.py EXAMPLE.json` and `python -B -m unittest -v` after extraction. Standard library only.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Original MIT release.
