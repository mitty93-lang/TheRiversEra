# OrbitWalkLimit v0.1.0

Compute the **exact** maximum steady electrical load for a directed transition graph with lossless capped storage. Each edge has a duration and total generated energy, and any allowed next edge may occur. Storage starts full. The model checks energy at segment boundaries; unit efficiency and zero standing loss are arguments of the calculation, not claims about flight hardware.

```sh
python -I -B orbitwalklimit.py EXAMPLE.json
python -B -m unittest discover -v
```

JSON fields are `capacity` (usable energy above reserve), `start` (node index), `node_count`, and `edges`, each `[from,to,duration,generated_energy]`. Use consistent units and supply noninteger quantities as rational strings. Generation and capacity are nonnegative, edge duration is positive. A sink permits a walk to stop; if no edge leaves the start, no load limit is implied and the result is null. Indices are zero-based. The solution returns independently limiting path and cycle witnesses; it rejects overlarge enumerations rather than returning an incomplete bound.

For load L, an edge's deficit is L × duration minus generation. Starting with a full store of capacity C, the greatest cumulative deficit over any consecutive timing interval along any allowed walk cannot exceed C. To see why, the energy after an edge is the lesser of capacity and entered energy minus the edge deficit. Iterating this recurrence gives capacity minus the greatest nonnegative suffix deficit of the path taken so far. A reachable cycle with positive deficit can repeat indefinitely and must therefore be excluded. If all reachable simple cycles have nonpositive deficit, erasing repeated-vertex cycles from a walk cannot decrease its remaining deficit. All walks then satisfy the storage bound exactly when each reachable simple path does. Thus the answer is the minimum of (C+total generation)/total duration on simple paths and total generation/total duration on simple cycles. A simple path may start at any reachable node because reached energy is never above C.

The example's two consecutive generation-free segments total 3 seconds. Capacity 2 J gives a 2/3 W path limit, below the 2 W cycle average. The independent oracle explores exact reachable (node, stored energy) states for an exhaustive bounded set of rational candidate loads. It performed 9,936 source evaluations across 324 synthetic graphs or capacity cases; exact thresholds and a strict nearby infeasibility check matched. Other tests cover rational times, unreachable cycles, tie witnesses, zero storage, finite stopping, isolated CLI and invalid duration.

This result complements the grid-certified [OrbitBracket](https://github.com/mitty93-lang/TheRiversEra/tree/24391bb02c619891008beb50253af0a999beb123/projects/orbitbracket), which handles segment retention and conversion effects outside this lossless theorem. It is an idealized reproducible model, not a flight specification.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT license.
