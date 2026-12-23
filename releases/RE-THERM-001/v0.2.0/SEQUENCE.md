# HeatBuffer retention sequence
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
LicenseRef-NULLIFY-Attribution-1.0 — LICENSE-SYNTHICSOFT-ATTRIBUTION.

Extends the preceding HeatBuffer retention/rate worksheet with a changing
sequence of daily modeled demand profiles. Each day's final heat stock is
the following day's exact initial stock. The CLI reports daily and aggregate
accepted energy, delivered energy, spill, unmet demand and retention losses.
This helps compare assumed profiles across several days without resetting
the stored energy at midnight.

Run:

    python -B heat_sequence.py sequence-example.json
    python -B -m unittest -v

Inputs: the existing seven material fields, an initial Wh stock, and
1–31 successive daily interval lists with at most 240 intervals total.
Every day must span 1,440 minutes; each interval uses the original
rate and retention fields. Interval rationals must have denominators <=1000.
All calculations carry exact fractions across day boundaries.

Example: starts at 100 Wh; accepts 420 Wh; delivers 192 Wh; loses 596/5 Wh;
finishes at 1044/5 Wh. Spill 180 Wh, unmet demand 108 Wh.
The result follows from conservation: 100+420 = 192+596/5+1044/5.
Four new tests, 2,052 independent two-day rational paths, 14 total tests.
Preserves the preceding 64 no-loss and 252 hand-recurrence tests.
The input factors are fictional and this is accounting, not physical
equipment qualification or material selection.
