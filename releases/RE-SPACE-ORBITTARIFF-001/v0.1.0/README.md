# OrbitTariff v0.1.0
RE-SPACE-ORBITTARIFF-001 · Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

Find the least purchased energy cost for a repeated ideal civilian power cycle, not merely whether the battery can keep a stated load powered. Input stages define integer demand, available free generation, a procurement limit and a tariff per energy unit. Enumerating capacity yields its cost frontier. Example: capacities 0 through 4 are respectively infeasible, 27, 20, 13 and 6 cost units. With capacity 4, three purchased units at tariff 2 and one free unit cover the later four units of load. Tariff 9 applies to remaining later purchases at smaller capacities. The exact period starts and ends at the same stock.

## Proof
Fix a starting reserve. For each possible stage-entry/exit reserve pair (s,t), conservation requires receipt d+t−s. A negative receipt is impossible because disposing of stored energy is not allowed. Otherwise using free generation first minimizes purchased energy without affecting any later phase: b=max(0,d+t−s−g). Reject b above the purchase limit. The edge represents one physically admissible transition under the stated idealized conservation law. Its cost is b times tariff. Inductively the cheapest prefix ending at each reserve equals the minimum over the previous feasible edges; price ties minimize total purchases. Enumerating every initial reserve and requiring final reserve equality then finds the exact discrete periodic optimum, or rules out all periodic schedules. At most O(n(C+1)^3) candidate transitions, with additional witness-path copying; the implementation bounds inputs for local use.

The independent oracle enumerates purchase and utilized-generation sequences first, then checks exact conservation and prefix span against capacity. It agrees in 12,288 cases plus the constructed tariff example. Generation and tariff values are illustrative. No orbit sensor, procurement connection, physical rate/efficiency, real power readiness, or operational claim.

Run `python orbittariff.py EXAMPLE.json` and `python -m unittest -v`. MIT; see LICENSE and NOTICE.
