# HabitatWater: one omitted delivery sensitivity

RE-HABITAT-001 | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

Compare a bounded allocation against the specified fictional outage scenarios,
both with all deliveries and with each individual delivery omitted. The
enumeration selects the smallest scheduled integer-unit total satisfying
all supplied numerical conditions, and reports every tied allocation and
scenario witness. Omitted quantities are excluded from delivered-volume
and mass-balance totals. The original multi-date solver is preserved.

Run: `python -B delivery_omission.py omission-example.json`.
The small arithmetic fixture changes the modeled minimum from one to two
units when a single omission is included. The prior larger worksheet has
no feasible allocation under its stated caps (26,620 scenario paths).
This is numerical sensitivity only, not a design recommendation, a physical
water supply prediction or a drinking-water safety determination.

Independent rational enumeration: 6,144 paths; 1,536 preceding allocation
paths and 1,767 prior split paths. Seven tests passed. The exact parent
archive digest is 645394c0c738f9cfc6d8f28182f9e686627d9e707b614a5e781645cdc6fa0bc3.
Canonical roadmap blob 5036a51bf4439e5737851844add19984ba0c91a0 identifies
HabitatWater as the closed-loop habitat workstream. Private checkpoint.
