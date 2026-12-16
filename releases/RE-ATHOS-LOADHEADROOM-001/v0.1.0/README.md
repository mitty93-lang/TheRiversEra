# LoadHeadroom v0.1.0

Find the largest shared entering-load budget that a **single fixed legal segment order** can tolerate under both a terminal-force cap and a mass cap. TetherBudgetGuard evaluates a budget supplied by the engineer. LoadHeadroom instead returns the exact budget ceiling, the order attaining it, the cap that binds, and the two worst-case output values at that budget. If no order meets both caps even with zero additional load, it reports that explicitly.

Provide initial force, force and mass caps, and one to five ordered chains of segments. Each segment is `[g,w,p,u]` in consistent units: signed acceleration, positive mass coefficient, nonnegative nominal entering load, and upper bound on its additional entering load. The model treats all segment perturbations as nonnegative and shares one total budget. Each positive multiplier `1+gw` transports the entering force after the nominal and uncertain loads. This is idealized static mathematics, not a design or qualification of hardware.

For any fixed order, superposition gives positive downstream coefficients for each uncertain entering load, separately for mass and terminal force. The worst-case increment under a shared budget is a concave, piecewise-linear function: fill available loads in descending order of their coefficients. Inverting each capped piecewise-linear response gives the maximum budgets for that order under force and mass. Their minimum protects both caps for every allocation, even if different allocations maximize the two outputs. Maximizing these minima across finite legal orders gives the globally largest robust budget. Budgets saturate at the sum of segment limits.

```sh
python -I -B loadheadroom.py EXAMPLE.json
python -B -m unittest discover -v
```

The example admits a shared load of exactly 4/5, selected by the 19/4 force cap; worst mass at that budget is 33/20 under the mass cap of 2. Verification used an independent direct-propagation oracle that exhaustively enumerates box-and-budget vertices at all subset-sum breakpoints and interpolates the cap root. Across 54 signed-acceleration cases it checked 4,753 vertices. The tests also exercise nominal infeasibility, a zero budget, fully saturated segment limits, and actual CLI behavior.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT licensed.
