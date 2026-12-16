# OrbitQuota v0.1.0

OrbitQuota selects a set of optional jobs for a repeating power profile while preserving the platform's mandatory electrical load. It takes a menu of permitted choices in each time window, required service quotas and declared reward points. It returns the highest-reward schedule that meets every quota and can repeat without exhausting usable storage. If several schedules tie, it selects the one requiring the least storage, then uses the choice labels to break any remaining tie.

```sh
python -I orbitquota.py EXAMPLE.json
python -B -m unittest -v test_orbitquota
```

Each segment specifies duration in seconds, generation and mandatory load in watts, storage retention and a list of choices. Each choice specifies its extra draw, credits earned toward named quotas and reward. A mandatory-only zero-work choice is required in every segment. The solver checks the exact bounded Cartesian menu, accounts for every exclusion and checks each admissible candidate with RetainBuffer's periodic energy calculation. The winning receipt gives delivered credits, optional electrical energy, required usable storage, segment-by-segment stored energy, retention loss and unused surplus. Mandatory-load infeasibility is different from a menu that can't support the requested quotas.

The small example moves the survey to the sunny segment and calibration to shade while delivering both quotas. On the illustrative 55-minute/35-minute orbit, 34 of 81 combinations met the quotas and energy constraints. The winning choice delivers five survey credits and one calibration credit at 22 reward points, with 1.7175 MJ of optional electrical work per orbit. [NASA's historical timing example](https://ntrs.nasa.gov/citations/20050192330) supplies the day/eclipse split only. The workload choices, powers and storage parameters are declared examples.

Seven tests include 324 independent finite-state schedule-oracle comparisons, exact CLI receipts, infeasible quotas and mandatory-load protections. Unlike DutySlot's one fixed rating through a transition graph, OrbitQuota selects from a menu in a single known repeating profile. The exact model does not cover unannounced profile changes, transient loads, or real flight qualification.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT license.
