# HeatBuffer discrete multi-scenario reserve sizing
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

Compare explicitly supplied fictional material-mass alternatives against
multiple finite heat-power schedules. Each alternative uses the existing
enthalpy capacity formula and interval retention/rate model. For each
scenario determine the minimum initial stock for full modeled delivery
and terminal reserve; for a shared unknown scenario use the maximum of
those exact thresholds. Replay every scenario from this common stock.
Report the least feasible sampled mass, without asserting a continuous
optimum or a physical equipment design.

    python -B heat_sizing.py sizing-example.json
    python -B -m unittest -v test_heat_sizing test_heat_reserve

The illustrative sample selects 10 kg among 2, 4, 6, 8, 10 kg; common
minimum modeled initial thermal stock 360 Wh. 15,624 independent sampled
scenario-stock points and 4,104 prior forward checks passed in five tests.
The fixed-rate impossible control stays infeasible regardless of mass.
This is fictional passive thermal energy accounting only, not real sizing,
installation or safety certification. Private checkpoint; parent SHA-256
8c0fb3b78636d756bc4e3b0a9c8c1094b379a936dd158c39fd5cc2a71ab06a12.
