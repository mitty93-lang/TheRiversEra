# OrbitCapacityExact v0.1.0

Find the **minimum usable storage capacity** that supports a specified steady load over every allowed walk in a lossless power-profile graph. If a reachable repeating profile drains the store indefinitely, return a positive-deficit closed-walk witness instead of a finite capacity. This is the inverse storage question to [OrbitWalkLimit](https://github.com/mitty93-lang/TheRiversEra/tree/729b7fd6614af094bf4b15bd0e3689702447e29a/projects/orbitwalklimit), which finds a load limit for a fixed store. This solver avoids enumerating paths and cycles.

```sh
python -I -B orbitcapacityexact.py EXAMPLE.json
python -B -m unittest discover -v
```

Use consistent units: `load` is constant power, each edge is `[from,to,duration,generated_energy]`, and the output capacity is energy above reserve. Input also includes zero-based `start` and `node_count`. Give fractional quantities as exact rational strings. Usable storage starts full, clips surplus at its capacity, and has no conversion or standing losses. Every declared transition out of a reachable node must be survivable; walks can stop at sinks.

For load L, let edge deficit equal L × duration minus generated energy. Starting from full, survivability is equivalent to requiring every contiguous deficit sum to be no greater than capacity. Each reachable node is a legitimate beginning of such an interval. Initialize the best deficit at zero in every reachable node, then relax all reachable edges with a frozen preceding pass. After k passes the values are the greatest deficits over walks of at most k edges ending at each node. If a magnitude still strictly improves in pass n, where n is the reachable-node count, an improving n-edge walk must contain a positive-deficit closed subwalk. Otherwise removing repeated nonpositive cycles leaves a simple path of at most n−1 edges whose deficit is no smaller. Therefore a stable maximum is the exact finite capacity, and an improving nth pass proves no finite capacity can support the supplied load. The solver makes at most n full edge passes, with finite witness bookkeeping; it does not enumerate the exponentially many possible walks.

The worked example needs exactly 2 J to sustain 2/3 W across two consecutive generation-free segments totaling 3 s. The 2 s + 1 s deficit walk is returned. Independent tests explored exact clipped battery states at 6,156 candidate capacities across 324 graph/load cases: 218 finite and 106 unbounded. All critical walks and cycle witnesses were checked with forward arithmetic. Also tested a 64-node graph, invalid duration, and isolated CLI behavior. Mathematical segment-boundary model only; not flight or hardware evidence.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT license.
