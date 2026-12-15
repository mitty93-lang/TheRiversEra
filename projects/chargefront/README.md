# ChargeFront v0.1.0

Find the minimum grid-aligned charge-power rating that supports a repeating variable-generation and variable-demand energy schedule, and identify slots or capacities where no charge rating can make that schedule feasible. This programme milestone extends EclipseBuffer’s constant-load test and BetaStorage’s orbit geometry to a supplied piecewise variable demand trace. It is an offline feasibility screen, not flight hardware, guidance, or deployment.

    python -I -B chargefront.py EXAMPLE.json

Input: steps [duration seconds, generation watts, demand watts], candidate capacities_j, protected reserve_j, discharge_w, charge/discharge efficiencies, and charge_step_w. Use quoted rational numbers or integer. Each result gives gross and usable energy, feasibility, minimum charge grid point with a periodic energy witness, and the reason why one step less fails. Both ratios must be in (0,1]; malformed input exits 2. Model interval limits are bus power. Accumulation and energy conservation use exact rational arithmetic.

Net energy at each interval equals generation minus demand. Passing that net trace to the unchanged EclipseBuffer periodic dispatch routine keeps the same capacity, power and efficiency semantics. Larger charge power never reduces available stored energy, so search the ordered grid by bisection. No rating above peak surplus can change a decision. For each feasible candidate the previous grid step is explicitly tested. The independent test enumerates reachable battery states and every charge rating for small cases, rather than calling the dispatch solver.

In a separate unit-duration ideal case with net powers [10, −5, 10, −5, 10, 10] W, a 5 J buffer needs 5 W of charge power; an 8 J buffer needs only 2.5 W. This demonstrates a real substitution across interleaved sun and load intervals even though the historical timing fixture instead has a hard capacity floor.
The authentic timing reference is the [NASA historical ISS 55-minute insolation and 35-minute eclipse planning discussion](https://ntrs.nasa.gov/citations/20050192330). The generation and load variations are original illustrative segments, not ISS data. This study assumes periodic piecewise constant loads, fixed efficiency and no sub-step behavior; a project would still need its own measured trace and engineering constraints.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
