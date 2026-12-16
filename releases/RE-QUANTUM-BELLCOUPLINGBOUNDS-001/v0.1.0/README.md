# BellCouplingBounds v0.1.0

Exact composed mean qubit fidelity given two residual Pauli marginals and no information about their coupling. The two declared distributions describe synthetic errors in a composition of Pauli channels. For these channels, phases do not affect the residual identity event, which occurs precisely when the two labels agree. No physical or calibrated channel claim is made.

For marginal masses a_i and b_i, the diagonal mass at label i is bounded above by min(a_i,b_i) and below by max(0,a_i+b_i-1). Both sum bounds are sharp simultaneously. For the upper bound, reserve each min(a_i,b_i) on the diagonal; at each remaining coordinate at least one side has zero residual mass, so there is no residual obstruction. For the lower bound at most one coordinate has positive forced diagonal mass delta. Put just delta there and remove it from both marginals. The remaining mass totals T=1-delta on each side. A single row i can access all columns except i, whose total is T-b_i after the subtraction; its residual mass is at most this because every residual a_i+b_i is at most T. Every set of at least two rows accesses every column. Thus all capacitated bipartite matching inequalities hold and an off-diagonal flow exists. If delta is zero, this same argument follows from a_i+b_i at most one. The exact flow routine returns both attaining couplings. Linear interpolation preserves marginals and attains every intermediate identity probability. Uniform pure-state mean fidelity is (1+2p_identity)/3.

For the synthetic marginals the sharp identity interval is [1/4,3/4]; independence instead yields a single point 7/16. The standard-library oracle independently enumerates all integer transportation tables for every pair of quarter-grid marginals, 1,225 problems. Such tables are feasible continuum couplings; attaining endpoints on the grid corroborates the analytic result, which does not assume rational lattice couplings. Three extracted tests include the exact CLI and frozen golden case.

Historical quantum context: Bennett et al., [Teleporting an Unknown Quantum State via Dual Classical and Einstein-Podolsky-Rosen Channels](https://doi.org/10.1103/PhysRevLett.70.1895), 1993. The marginal coupling result concerns declared synthetic Pauli models, not broader recovery, statistics inferred from data, or hardware readiness.

Run `python -B -I bellcouplingbounds.py EXAMPLE.json` and `python -B -m unittest -v` after extraction.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Original MIT release.
