# OrbitMomentLaw v0.1.0

Sharp expected first-shortfall risk when a globally fixed transition parameter is drawn once per synthetic trajectory from a declared finite support, and the only known property of the mixing law is its mean. The transition model is the same rational affine finite storage recurrence as CubicOrbit, with at most three steps. It produces each conditional risk exactly. This study does not infer the support or weights from data, optimize a continuum, or redraw the parameter between transitions.

Consider nonnegative weights constrained to sum to one and to have the declared mean. The objective is the linear weighted sum of conditional risks. Feasible weights form a nonempty compact polytope. An extreme point cannot have three positive coordinates: the two homogeneous moment equations admit a nonzero direction on any three coordinates, and sufficiently small positive and negative steps stay feasible, contradicting extremality. A linear objective has an attaining extreme point; enumerating the singleton at the mean, if available, and all strict straddling pairs therefore finds the exact minimum and maximum. For a < mean < b, solve the two moment equations with weight (b - mean)/(b - a) at a. Each returned witness can be checked directly. This is the elementary finite case of a broader moment-set principle; see Gerhard Winkler, [Extreme Points of Moment Sets](https://doi.org/10.1287/moor.13.4.581), Mathematics of Operations Research 13(4), 1988.

For the synthetic conditional risk p squared times (1-p), support {0, 1/4, 3/4, 1} and mean 1/2, the sharp expected risk is [0, 3/32]. Evaluating the risk at the mean gives 1/8, above the sharp upper bound; the mean is not an admissible support value here. Plug-in values are comparators, not probabilistic estimates. This result is conditioned on the declared support and is not a statement about physical hardware or flight risk.

The independent verifier expands paths directly and exhausts all feasible eighth-quantized complete mass allocations over support {0, 1/2, 1} at all eighth-grid means for 576 models/horizons/means. Those allocations include each possible singleton and straddling pair for this particular grid; returned witnesses are checked independently. Five tests also exercise edge endpoints, bad means and actual extracted CLI bytes.

After extraction, run `python -B -I orbitmomentlaw.py EXAMPLE.json` and `python -B -m unittest -v`. Standard library only.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Original MIT release.
