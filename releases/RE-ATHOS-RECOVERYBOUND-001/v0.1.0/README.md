# RecoveryBound

This offline mathematical companion to ReserveReturn finds the highest constant emergency load on a declared grid that survives a finite modeled segment sequence and meets required usable stored energy at a restoration deadline. It differs from periodic sustainability and from measuring recovery time at a predetermined load.

Over a segment, usable storage changes by delta after power caps and conversion losses, with surplus spilling at capacity. If the following segment requires at least t, the prior minimum is max(0,t-delta), provided both requirements fit capacity and the discharge power limit holds. Backward induction gives a necessary and sufficient minimum initial state; monotonicity in constant power permits exact integer-grid search. A missing next minimum indicates a hard capacity/rating obstruction or an out-of-grid successor (check whether next_w is null). No hardware control, safety certification or live deployment.

Run `python -I -B recoverybound.py EXAMPLE.json`. Above-capacity terminal energy exits 2. The finite illustrative case has eclipse followed by a recharge window, with explicitly modeled loads, no hardware data. Tests independently enumerate forward trajectories and all load-grid possibilities.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
