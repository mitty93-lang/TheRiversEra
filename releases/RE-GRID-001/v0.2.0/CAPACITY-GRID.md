# HomeGrid sampled capacity alternatives
The Rivers Era | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

For the previously reviewed passive fictional interval accounting model,
compare a finite list of battery capacity alternatives against identical
multiple reserve, unserved-energy and curtailment constraints. Each
candidate receives its own complete exact initial-energy envelope. The
worksheet's original initial state is replaced by the reserve for input
validation; the calculation then ranges over all permitted starting stock.

    python -B capacity_grid.py capacity-grid-example.json

The sample compares capacities 2,3,4,5,6 model kWh. The smallest feasible
sampled capacity is 5, with initial interval [3,137/40]; capacity 6 has
interval [3,177/40]. This is an exact comparison of supplied discrete
alternatives, not an optimum across unsampled capacities or an equipment
recommendation. Independent forward rational arithmetic checked 14,080
paths for multiple candidate capacities and starting states.

    python -B -m unittest -v
