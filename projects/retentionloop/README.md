# RetentionLoop v0.1.0

Find the minimum repeatable storage capacity when retained energy varies by interval. This standalone mathematical companion adds carryover leakage, not conversion efficiency or charge/discharge power limits. It models boundary states (Wh), not deployment.

    python -I -B retentionloop.py EXAMPLE.json

Set steps to [retention, signed_net_Wh] pairs, and capacity_wh to a bound or null. At each boundary s_next = a*s + d - c, where c≥0 is curtailment, and 0<a≤1. Use strings for fractions and decimals. The illustrative two-step case needs exactly 500/9 Wh; with a 60 Wh cap it is feasible. A zero retention factor is outside this version and fails with exit 2. All-ones retention reduces to CyclicReserve.

For a window from boundary i, compose its uncurtailed forward map A*x+B. Every prefix must remain nonnegative, so the minimum initial requirement r_i is the greatest of 0 and all prefix thresholds −B/A for one cycle. Curtailment cannot improve a later prefix. The full-period map also must satisfy A*x+B≥x for any repeating feasible state. Since A≤1, if r_i violates this test, every larger x violates it too. Conversely the backward requirement is the composition of max(0,(next−d)/a). Its one-period map sends terminal requirement r_i to max(r_i,(r_i−B)/A), so at each boundary the tested condition makes r_i a fixed point. Iterating backward from the all-zero vector reaches the first-cycle lower-bound vector r; one further full cycle leaves it unchanged. The one-step iterates are monotone, so this implies the one-step map also fixes r. The resulting states close the cycle with nonnegative curtailment. The largest r_i is the minimum common capacity.

The implementation includes the leakage and curtailment ledger and exercises independent exact forward saturation-branch inequality elimination. The original examples illustrate mathematical behavior, not measured flight data.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
