# OrbitGapMass v0.1.0

Exact second-moment feasibility for a shared parameter P that can only lie on two disconnected bands [0,L] or [R,1], with 0≤L<R≤1. The mean m and high-band probability w are stipulated. Return the sharp attainable second raw moment range across all Borel laws, and an explicit finite law for any requested moment in that range. This is not estimation of membership, a claim about measured populations, or a physical model of orbital operations.

Write h=E[P·1(P≥R)], the unconditional high-band contribution to the first moment. Conditional band feasibility yields h∈[max(wR,m-(1-w)L), min(w,m)], and every point in this interval can be attained using band means. An empty h interval is a genuine contradiction for the supplied mean and high-band mass.

At fixed h and 0<w<1, Jensen's inequality gives the sharp lower second moment (m-h)²/(1-w)+h²/w, attained by a single atom at each band mean. The quadratic minimizes at h=w m before interval clipping. For the upper moment use the secant bounds p²≤L p in the low band and p²≤(1+R)p-R in the high band. Their expectation is L m+(1+R-L)h-Rw, strictly increasing in h; choose its largest feasible h and split each band mass between that band's endpoints. These constructions extend to a zero band mass by omitting the empty band, and to singleton bands without division by zero. Combining the minimum and maximum witness laws changes only the second moment and attains every value in the envelope. See Bhatia and Davis, [A Better Bound on the Variance](https://doi.org/10.1080/00029890.2000.12005203), 2000, for related bounded variance inequalities.

Synthetic gap (1/4,3/4), m=w=1/2: attainable second moment [5/16,1/2]. A request for 3/8 gives a constructed law; the otherwise unit-interval-feasible moment 1/4 is impossible under the gap and band mass. Tests independently enumerate a rational linear grid with moments and band mass using Gaussian elimination for 324 cases, including incongruent mean cases and degenerate bands, checking all returned witness masses and support. Grid corroboration complements the continuum proof and is not its basis.

Run `python -B -I orbitgapmass.py EXAMPLE.json` and `python -B -m unittest -v` after extraction. Standard library only. All illustrative variables are synthetic.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Original MIT release.
