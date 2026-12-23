# HabitatWater discrete resupply threshold across timing scenarios
The Rivers Era | RE-HABITAT-001 | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

The previous timing envelope compares a fixed modeled delivery quantity
across supplied outage starts and resupply dates. This extension solves
the inverse question: what is the minimum number of discrete delivery
units that meets the chosen modeled minimum stock and maximum unserved
budget in every supplied timing scenario?

    python -B delivery_boundary.py delivery-example.json

The example considers 15 combinations in the prior fictional four-crew,
30-day accounting model, with a six-day outage, five starts and three
early delivery days. The scenario thresholds meet at eight one-liter
model units; the three scenarios with outage start day 25 bind. This
quantity is the mathematical threshold for these assumed inputs, not a
recommendation for a real habitat or a safety or potable-water claim.

For each fixed timeline, the native daily model's processing and
remaining wastewater are monotone in wastewater inventory, recovered
water is monotone in processed amount, and delivery, clipping, use and
captured wastewater preserve monotonicity in both stock variables.
Minimum modeled supply stock is nondecreasing with delivery quantity
and cumulative unserved demand nonincreasing. The bounded integer
search therefore finds the first feasible modeled amount, or reports
that even the cap fails. Each positive boundary includes a separate
one-unit-less calculation. The maximum of scenario minima is the common
threshold if every scenario is feasible. The native decimal model's
precision and accounting conventions remain unchanged.

Independent exact rational forward enumeration over 48 fictional small
worksheets compared 3,888 discrete paths and all scenario minima.
Nine worksheets had a common feasible modeled amount. Every feasible
set was a contiguous upper interval on the tested grid; sixteen native
regression tests passed.

    python -B -m unittest -v
