# OrbitTieDiagnosticForwardShortening v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

What if the six-tick expiry ceiling is addressed by changing the forward timetable instead of keeping readings longer? For each of six forward positions, shorten that position by one tick in each timetable that has more than one tick there. Keep the same 76 original informed reference orders. A one-tick gap is never shortened below one; ending times need not remain identical after this change.

Position 3 is best for the ideal benchmark with known timetable and instant recall: 76, compared with 70 for position 4. But position 4 is best for the actual robust four-flag policy with original recall durations: 66 versus 60 at position 3. Reports are recomputed on the altered timings, with the original one-wrong and one-missing allowances. Choosing by ideal capacity therefore selects a different phase than choosing by attainable policy performance.

Independent literal readback checks all 912 phase/order/observation comparisons. Run python -m unittest -v. Synthetic schedule only; no operational deployment claim.
