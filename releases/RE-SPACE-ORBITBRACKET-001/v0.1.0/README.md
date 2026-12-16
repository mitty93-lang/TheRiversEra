# OrbitBracket v0.1.0

OrbitBracket estimates how much steady electrical load a modelled orbiting platform can sustain across every declared sequence of power profiles. Give it the storage limits and legal profile transitions. It returns a certified feasible load, a certified upper bound, and the remaining uncertainty from its energy grid.

```sh
python -I orbitbracket.py EXAMPLE.json
python -B -m unittest -v test_orbitbracket
```

Supply the same JSON fields as OrbitGraphReserve: usable storage is total capacity minus reserve; rates are watts, times seconds and energy joules; efficiency and retention are fractions. Each directed edge supplies a complete equal-duration profile with rows for duration, generation and retention. Allowed transitions are adversarial; all must work from the named starting node. The store may start full. Both estimates are over **whole milliwatts** for this segment-boundary model.

At each segment, apply retention and the load, reject negative usable energy before rounding, then cap at usable capacity. The lower model rounds down and the upper model rounds up on the same grid, including the exact capacity even when it is not a multiple of the step. These updates preserve order, so exact energy lies between the two model trajectories along every common path where applicable. A floor-path invariant certifies physical feasibility. Failure even in the optimistic model certifies infeasibility; the highest one-segment generation is also a physical upper limit, since higher loads drain the store on every possible segment. The finite fixed point eliminates starts that cannot survive every outgoing edge. The result includes the lower invariant and the first whole-milliwatt load excluded at the top. Finer nested grids can tighten the interval without removing the true limit.

The small two-profile example has a closed-form continuous limit of 26/7 W. At a 0.1 J grid, the whole-milliwatt certificate is 3.700–3.749 W. An illustrative 55-minute/35-minute timing profile narrows from 641.077–644.441 W at a 10,000 J step to 642.037–642.878 W at 2,500 J. The [NASA historical paper](https://ntrs.nasa.gov/citations/20050192330) supplies timing context only. Generation, storage, efficiencies and retention are declared scenario inputs, not mission measurements. This is a reproducible design-research calculation, not flight or hardware qualification.

Seven tests include an independent direct-state viability oracle evaluated on 1,500 games, two analytic limits, nested refinement, nonuniform capacity, zero capacity and CLI rejection. The model does not include intra-segment excursions, electrical or thermal transients, or uncertainty not represented in the input graph.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT license.
