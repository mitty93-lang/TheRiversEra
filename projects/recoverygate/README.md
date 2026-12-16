# RecoveryGate

Determine the smallest recycling conversion yield that maintains modeled potable reserve for all outage placements and all capture fractions in an input interval. TankPair and ResupplyWindow studied tank and delivery decisions; RecoveryGate instead answers an equipment requirement question with tank volumes and initial supplies fixed. It uses HabitatWater's exact original daily water accounting, not a physical water-quality model.

For fixed outage schedule, the wastewater remainder after limited processing is nondecreasing in previous wastewater. Raising capture adds captured water and cannot reduce wastewater, while a higher processing yield cannot reduce potable inflow; capacity caps and served demand are monotone. Inductively the smallest capture gives the adverse outcome for this specific model. Search the declared yield grid for the smallest passing point across all outage starts. A report shows the preceding grid failures, both capture endpoint results, and possible insufficiency even at unit conversion yield.

Run `python -I -B recoverygate.py EXAMPLE.json`. Quantities are liters or fractions; expected inputs and outage days are synthetic scenario data. A reversed interval exits 2. The independent test evaluates every yield grid point across distinct tank/time parameters with Fraction arithmetic and direct forward state updates. No drinking-water safety or physical equipment certification.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
