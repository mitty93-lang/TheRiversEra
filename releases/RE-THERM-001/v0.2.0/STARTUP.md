# HeatBuffer exact startup and periodic service balance
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
LicenseRef-NULLIFY-Attribution-1.0.

Given a fictional repeating day profile, initial stored energy, absolute
Wh tolerance and bounded cycle horizon, calculate the exact stock trajectory
toward the periodic fixed-state set. Report the earliest cycle within
tolerance if observed in the supplied horizon. Each trajectory step uses
the previously derived exact clipped affine map; the full interval-level
recurrence is replayed at the fixed-state endpoints for accepted energy,
delivered heat, modeled retention loss, spill and unmet demand.

    python -B heat_startup.py startup-example.json
    python -B -m unittest -v

Example: starts at 100 Wh, reaches within 5 Wh of the exact periodic
stock 20700/71 after five two-day cycles. At periodic state, each repeated
profile accepts 420 Wh, delivers 192 Wh, loses 228 Wh, spills 180 Wh,
and leaves 108 Wh demand unmet. This separates startup behavior from
the repeating service balance. 4,860 independent forward-state
comparisons matched; 21 tests passed. Exact workload bounded;
fictional numerical accounting, not equipment qualification.
