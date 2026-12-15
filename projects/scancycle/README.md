# ScanCycle v0.1.0

Find the minimum expected acquisition time for a synthetic switch-scanning menu. Each run starts at menu beginning with a single intended option. Selecting it succeeds independently on each visit, at the end of its dwell. Slips only delay that selection; they never activate another action. This mathematical companion to SwitchReview does not collect signals or make clinical claims.

    python -I -B scancycle.py EXAMPLE.json

Supply JSON with retry set to continue or restart and options containing [label, intent probability, dwell ms, success probability per visit, failure recovery ms]. Rational strings preserve exact comparison. A zero-success option with positive intent probability returns an unreachable result. Malformed values return exit 2 with no JSON. A zero-probability option still takes time when scanned.

Let C_i be time after the first dwell of i, D the total menu dwell, p_i the intent weight, q_i the independent success probability and r_i the recovery delay. Expected failed attempts are (1−q_i)/q_i. A continue failure incurs D+r_i each time, whereas a restart failure incurs C_i+r_i. Thus order-dependent mean time is Σw_i C_i with w=p for continue and w=p/q for restart. All other terms are independent of order. Swapping adjacent i,j changes the cost by w_j d_i − w_i d_j; sorting descending w/d eliminates each inversion and is optimal. Absent targets contribute zero order weight.

The original example prefers the faster, less frequent option first: 7 ms versus 10.4 ms for highest frequency first. Another test shows that restart and continue differ when a target has higher retry risk. The model is verified against independently evaluated Markov first-step equations for every permutation across 160 synthetic configurations. It assumes deterministic dwell, fixed intent, independent retries and no mid-scan decisions.

[W3C WCAG 2.2 Timing Adjustable](https://www.w3.org/TR/WCAG22/#timing-adjustable) provides human-interface context; the scheduling result is derived and checked here, not claimed to be a conformance test.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
