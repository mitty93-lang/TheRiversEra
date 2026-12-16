# OrbitFiniteEnvelope v0.1.0

An exact load-to-storage curve for a finite lossless mission on a modeled orbital electrical transition graph. Given a start node and a time horizon, size one initially full usable store for every possible sequence of completed transitions. The program reports the breakpoints and an exact critical walk, not just one sizing point. It does not extrapolate the finite horizon to indefinite operation.

## Result

For the included five-node example and a 5 s horizon, the envelope equals L J for load L in [0,2) W, (2L−2) J in [2,3) W, and (5L−11) J from 3 W onward. At 11/4 W the exact capacity is 7/2 J. One disconnected zero-generation edge cannot constrain any route. Changing the horizon can admit a new critical walk and change the entire curve.

## Method

Model each complete edge as an energy balance: positive integer duration t (seconds), nonnegative rational generation g (joules), and deficit tL−g. The initially full store loses the deficit, with surplus clipped at capacity. The required usable capacity on one complete route is the maximum nonnegative sum of deficits over its contiguous subwalks. To prove this, track the gap to a full store: its recurrence is the larger of zero and the previous gap plus the current deficit, hence it equals the maximum suffix deficit at every prefix. Nonnegative stored energy along every route is equivalent to bounding those suffixes.

A subwalk of duration d beginning at node a can occur by horizon H exactly when the shortest duration from the start to a plus d is at most H. For each duration, compute the least generated energy of any such subwalk using the recurrence over first edges and shorter durations. All subwalks with the same duration have the same load slope d, so only the one with least generation can constrain the envelope. Add the zero-capacity line. The upper hull of resulting affine lines has monotone slopes and exact rational breakpoints. At a breakpoint the report selects the line to the right; both lines give the same capacity.

The bounded dynamic programme uses O(H(|V|+|E|)) candidate evaluations plus shortest paths; witness copying adds overhead. No orbit propagator, discharge loss, power-rate limit, partial-edge constraint, or hardware certification is modeled. Ensure finer edges represent any within-transition constraint of interest. Illustrative graph and proof are original; no observed mission data are claimed.

## Run

Python 3.10 or newer, standard library only. Run `python orbitfiniteenvelope.py EXAMPLE.json` then `python -m unittest -v`. Input edge rows are [source,target,duration_s,generated_j]; parallel edges and cycles are supported. Node and edge caps are 64 and 512, horizon cap 128 seconds. The extracted tests compare to a separate chronological battery recurrence over every completed route: 4,176 exact load checks across 270 graph/horizon combinations. Tests also exercise zero horizon, maximum horizon, the exact fixture through the CLI, and invalid input.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
