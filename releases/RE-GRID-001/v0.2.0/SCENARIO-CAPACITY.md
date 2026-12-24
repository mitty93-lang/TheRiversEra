# HomeGrid common capacity and initial-stock comparison
The Rivers Era | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

A single capacity and starting stored-energy value may need to satisfy
several separately specified fictional passive household scenarios.
Calculate each scenario's exact feasible interval for each discrete
capacity alternative, and intersect them. Report individually impossible
scenarios separately from mutually conflicting feasible intervals.

    python -B scenario_capacity.py scenario-capacity-example.json

The sample has two distinct deadline requirements. At five modeled
kWh each scenario is individually feasible but their initial-stock
intervals conflict. At six modeled kWh the intervals overlap. The
minimum is over supplied alternatives only. The scenario paths are
separate hypothetical worksheets, not sequential battery operation.
Exact independent rational forward arithmetic checked 22,528 paths
with two scenarios and multiple capacities per worksheet. No actual
equipment sizing, dispatch, installation or safety qualification.

    python -B -m unittest -v
