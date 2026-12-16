# TetherInventory

TetherOrder studies unrestricted mathematical reordering. TetherInventory holds actual segment altitudes and point loads fixed, then compares static material assignments under a stock-length constraint and maximum modeled area. This advances TetherSegments from evaluating a fixed assignment to selecting a lowest-mass feasible candidate under declared inventory. It is a finite numerical study, not a deployable tether design or qualification of a joint, material lot, climber, or orbital structure.

Inputs are fixed [top altitude km, entering point load N] intervals below geostationary altitude, common static safety factor, model area cap in m², and allowed T1100G stock in km. Material labels and Earth constants are the unchanged TetherSegments assumptions. For given material and radius span the integrated force multiplier and unit-input mass scale linearly with incoming force. This allows precomputing a table without changing the physics, then enumerating every material assignment. Below GEO the model force increases within each span, so maximum area for that span is at its top. The inventory metric is installed length, not cost or unprocessed fiber inventory.

Run `python -I -B tetherinventory.py EXAMPLE.json`. Descending altitude exits 2; an infeasible but valid screening case reports feasible=false. A separate coupled fourth-order Runge–Kutta integrator independently evaluates both tension and mass and repeats the whole finite selection. Inputs are illustrative. Primary JPL constants and producer references are carried in TetherSegments: https://github.com/mitty93-lang/TheRiversEra/tree/36cddbbe6161b13ba4a4217592bd0e6f39f6f90b/projects/tethersegments .

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
