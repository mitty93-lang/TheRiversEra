# EclipseBuffer ramp sensitivity · private engineering candidate
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

Run `python -I -B ramp.py EXAMPLE.json --ramp 60`. Use optional `--charge-w 450` for a charge-limited case. Input format follows the pinned [EclipseBuffer RE-SPACE-STORAGE-001 v0.1.0 release](https://github.com/mitty93-lang/TheRiversEra/tree/d7a1d4031710146f40bd33a77147465bf3dd7bcf/releases/RE-SPACE-STORAGE-001/v0.1.0). The published example derives only the 55/35-minute timing from NASA; power, storage and efficiencies are illustrative.

Two equal linear ramps replace portions of a constant sunlight segment. A constant load is feasible exactly when discharge power fits, loss-adjusted cumulative demand across the contiguous deficit block fits usable storage, and the capped charging surplus can restore that deficit. Assumes a repeating orbit with one continuous positive-energy portion and one continuous withdrawal portion. Reports the last feasible and first infeasible 1 mW points using exact fractions. This is a modeled load boundary, not flight certification.

Capacity terms: required usable energy is the computed largest contiguous withdrawal. Gross physical capacity must include the protected reserve in addition to that energy. The included example defines 2.1 MJ gross and 0.3 MJ reserve (1.8 MJ usable). Its zero-ramp operating point requires 1.568070 MJ usable; that figure is not the installed capacity. Ramp durations are illustrative and not measured orbital ingress/egress data.

Run `python -I -B test_ramp.py` to exercise the packaged CLI, including independent numerical endpoint bounds.
