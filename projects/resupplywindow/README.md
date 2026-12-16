# ResupplyWindow

Compare when to schedule a single guaranteed emergency water delivery for a modeled closed-loop habitat where the recycler can stop on any day of a prescribed horizon. Unlike OutageDocket, which sizes opening inventory, this holds starting fill and both tanks fixed, then finds the minimum external delivery on the supplied grid for each allowed delivery day. The report names the outage placements that fail at an infeasible upper limit or one step below a feasible result.

The exact unchanged HabitatWater engine models daily processing, conversion yield, availability, curtailment and spills. Adding water at a fixed delivery time cannot reduce available stock or captured wastewater by monotonicity of the inventory updates. Therefore every passing delivery amount has only passing larger amounts and binary search identifies the first passing grid point for all outage starts. The result assumes one guaranteed delivery, a fixed daily crew demand and one contiguous recycler outage. It does not cover flight hardware, drinking water safety or operator intervention.

Run `python -I -B resupplywindow.py EXAMPLE.json`. A nonsensical outage length exits 2. Independent exact forward accounting tests every intermediate delivery increment rather than using the production search.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
