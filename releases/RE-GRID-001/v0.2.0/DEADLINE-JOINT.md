# HomeGrid exact multi-deadline reserve, shortfall and curtailment
The Rivers Era | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

For a fictional passive household energy model with independently bounded
interval demand and generation, the analyst may have several deadlines:
a morning stored-energy requirement, afternoon cumulative curtailed energy
budget and later maximum unserved-energy budget. This extension computes
one exact initial-energy interval satisfying every supplied requirement
for all admissible interval trajectories within this mathematical model.

    python -B deadline_joint.py deadline-joint-example.json

The worksheet reuses the existing exact battery profile. Each checkpoint
names a unique existing interval label and supplies a minimum stored-kWh
bound, cumulative unserved-kWh maximum, and cumulative curtailed-kWh
maximum. The solution evaluates the conservative low-net-generation
corner for storage and unserved budgets and high corner for curtailment,
at each prefix. It intersects all lower and upper initial-energy
boundaries. Empty intersections are reported as infeasible, distinguishing
a single impossible requirement from mutually conflicting feasible ones.
The example yields the exact interval [3,137/40] modeled kWh: morning
reserve and curtailment requirements bind. Increasing the morning
modeled reserve to 4 creates conflicting requirements although each alone
is feasible. Arithmetic is exact rational; these are scenario assumptions
and not measured equipment performance.

An independent rational forward recurrence enumerated all 64 corner
paths at an initial-stock grid and exact reported boundary points over
42 fictional three-interval scenarios: 24,192 forward trajectories matched,
with ten feasible scenarios. All 23 tests passed. No live measurements,
device, electricity dispatch, safety rating or physical installation.

    python -B -m unittest -v
