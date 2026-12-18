# OrbitTieWindowOpeningFrontier v0.1.0
A closed maintenance boundary may be openable at a setup price. This follow-up to OrbitTieMaintenanceWindows treats the opening budget and subsequent worst campaign-average reading bill as separate objectives. Each boundary has its own directed edge table; zero means free, a positive value buys permission, and an absent edge is not available. Each complete campaign uses one fixed two-world scenario and must close through the last boundary.

Fix an initial schedule and carry the last schedule, two accumulated world bills, and paid opening price. Prefixes with the same four values admit identical continuations. Price the closing edge, then keep all nondominated pairs of opening cost and average reading bill. Only opening cost changes when paying a window fee; it is intentionally not added to the reading average. This is an exact finite-state algorithm, not a promise of polynomial scaling.

For A=(5,9), B=(8,6), three assignments, free stays, and paid directed windows, the complete frontier is (0,8) and (3,7). B,B,A pays 2 for B to A before the last run and 1 for A to B at the closing seam. A budget of 1 or 2 cannot improve the all-B solution. A zero cost change at the closing edge is not assumed.

Run python -B -m unittest -v test_opening_frontier.py. The separate oracle enumerates 3,825 literal sequences across 90 cases and checks every returned witness. Costs are synthetic. MIT. Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
