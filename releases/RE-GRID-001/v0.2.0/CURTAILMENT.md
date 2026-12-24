# HomeGrid passive joint curtailment and shortfall envelope — RE-GRID-001
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

For the existing ideal household interval accounting model, compute the
exact initial stored-energy range satisfying a bound on modeled unserved
load and a bound on modeled curtailed surplus in every independent
interval meter-range trajectory. This is an offline fictional planning
worksheet; no equipment is controlled or selected.

The low-net corner maximizes cumulative unserved energy. The high-net
corner maximizes curtailed energy because stock is monotone in prior
stock and net generation, and curtailed surplus is monotone in both.
Cumulative curtailment is nondecreasing in initial stock, whereas
cumulative unserved energy is nonincreasing. Track piecewise-linear
curves with exact rational breakpoints as each storage cap becomes
binding. The lower bound on initial stock comes from the worst unserved
corner and the upper bound from the worst curtailment corner. If they
do not intersect, no initial state satisfies both constraints for all
allowed trajectories.

    python -B curtailment.py curtailment-example.json
    python -B -m unittest -v

Sample 1.5 kWh maximum modeled unserved, 0.75 kWh maximum curtailment:
robust initial energy interval [8/3,137/40] kWh. Independent forward
rational simulation verified 23,040 trajectories at grid and exact
boundary points, including both range corners and intersection tests.
The first test passed budget strings where the existing schema requires
numeric values; corrected the fixture, retained the failure and reran
all twenty tests successfully. Previous source and private parent
retained exactly. No physical measurement, outage claim or equipment
recommendation.
