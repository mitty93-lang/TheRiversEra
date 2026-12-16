# OrbitSwitchRisk v0.1.0

Exact first-shortfall risk for an initially full, lossless electrical store over a finite sequence of explicitly declared stochastic profile switches. Unlike the worst-case finite-horizon envelope, this study weighs path alternatives. Unlike an optional-work menu, no choices or controls are optimized.

A transition gives a probability and a net draw in integer joules. Negative draw is a surplus, clipped at capacity. The next-step distribution depends only on the current profile; parallel outcomes distinguish draw or next profile even when they share an origin. The horizon counts transitions, not seconds. The store is mission-failed at the first transition whose net draw exceeds the current energy.

Track only surviving joint profile–charge mass; each live cell transfers its exact rational probability across outgoing transitions. A transition that would produce negative charge instead contributes to first-failure mass and the expected magnitude of the first shortfall. This recurrence is exact by partitioning histories into disjoint prefix events; cumulative first-failure plus surviving mass must be one. The terminal distribution is unconditional surviving mass. The conditional loss divides unconditional expected first unserved energy by the failure probability; it is null when no path fails. Later failures, energy missing beyond the first failed transition, and sub-transition power constraints are not estimated.

In the supplied synthetic example, a 3 J store survives with probability 1/2 across three transitions; first-shortfall mass is 0, 1/3, then 1/6. The conditional first shortage is 1 J. These probabilities are declared demonstration inputs, not empirically inferred or spacecraft reliability estimates.

## Run

Python 3.10+, standard library only: `python orbitswitchrisk.py EXAMPLE.json`, then `python -m unittest -v`. Input rows are `[origin,destination,probability,net_draw_j]`. Outgoing probabilities must sum to exactly one at each state. Current bounds are 16 states, 96 transitions, 128 J capacity, and 32 steps. Dynamic-state work is at most O(horizon × (capacity + 1) × transitions), excluding rational arithmetic costs.

The independent oracle enumerates 9,144 complete weighted histories across 504 graph/capacity/horizon/start combinations and directly checks the first shortage and eventual surviving stored-state distribution, including cases with zero-probability branches. Four packaged tests cover oracle agreement, the analytical example, maximum horizon/capacity, and the isolated CLI.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
