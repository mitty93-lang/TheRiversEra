# OrbitRiskSlice v0.1.0

An exact shortfall-risk range over a declared strictly convex rational polygon of shared transition parameters. At most two affine-weight transitions are permitted, so failure probability is quadratic in the parameters. Edge laws must remain probability distributions over the entire surrounding unit square, even though the risk decision concerns only the polygon. This deliberately excludes laws valid only on the slice. The underlying fixed-law shortfall probability recurrence is inherited from OrbitRiskBox. The distinct contribution is exact attained extrema over a correlated region, rather than outer Bernstein enclosures over an independent box.

The candidates are all vertices, the interior stationary point of each nonconstant quadratic edge restriction when it exists, and any unique interior stationary point of the two-dimensional quadratic. Any boundary extremum lies at a vertex or a stationary point of an edge; a constant edge needs only its endpoints. An interior extremum has zero gradient. With singular Hessian, if any stationary point exists the entire stationary affine line has that same value, and through the compact polygon it reaches the boundary. With zero Hessian the objective is affine, or constant; vertex coverage is enough. Thus a finite rational candidate set attains both true extrema; sampled values are not used to estimate the extrema.

The synthetic risk is pq. The maximum is 1 on the independent unit square but 1/4 at (1/2,1/2) under the correlated restriction p+q<=1, and its minimum remains zero. The 192 direct rational weighted-path cases independently verify all attained witnesses and the polynomial on exact rational grids. Additional tests exercise singular stationary ridge, interior stationary point, clockwise-input rejection, and exact isolated CLI output.

NASA Glenn's [historical ISS battery report](https://ntrs.nasa.gov/citations/20050192330) illustrates civilian storage across sunlight/eclipse phases. Here all parameters, capacity fixtures and outcomes are synthetic. The result neither estimates a probability distribution on the polygon nor certifies hardware or orbital operations.

Extract, then run `python -B -I orbitriskslice.py EXAMPLE.json` and `python -B -m unittest -v`. Standard library only.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Original MIT release.
