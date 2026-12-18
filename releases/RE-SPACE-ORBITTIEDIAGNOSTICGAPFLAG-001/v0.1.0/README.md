# OrbitTieDiagnosticGapFlag v0.1.0

If an operator can install only one timing readout, where should it go and how precise does it need to be? This finite storage diagnostic example compares an exact reading with a one-bit warning. It finds a case where a cheap early flag preserves all the viable checklists, but a perfect measurement at the wrong time does not.

Reuse the stress timetable of [DiagnosticTimetableInformation](https://github.com/mitty93-lang/TheRiversEra/tree/7df655a59f8899317e25a03d825be84753cc7626/releases/RE-SPACE-ORBITTIEDIAGNOSTICTIMETABLEINFORMATION-001/v0.1.0). The allowed range is three measurements, two recalls, and expiry age seven. Fast diagnostic IDs are 1 and 5. The three candidate nominal timetables all have twelve elapsed ticks. In this new experiment the policy gets a timing report on only one selected forward advance, regardless of whether that check is performed or passed. A bit is true when the observed gap equals or exceeds the chosen threshold. At all other advances the gap is not reported. The policy must be legal for every remaining timetable; no recall may probe expiry for free.

| Report after advance (one-based) | Exact elapsed gap | Gap ≥2 | Gap ≥3 | Gap ≥4 |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 76 | 76 | 76 | 76 |
| 2 | 76 | 76 | 72 | 72 |
| 3 | 76 | 76 | 76 | 76 |
| 4 | 72 | 72 | 72 | 72 |
| 5 | 76 | 76 | 76 | 72 |
| 6 | 72 | 72 | 72 | 72 |

Counts are qualifying fixed orders out of 720. Blind timing alone gives 72, and knowing the complete timetable gives 76. Thus a first-advance bit at threshold four is sufficient to attain the full-information count within this fixture. At advance 2 the grade of the flag changes the answer: threshold two retains all 76 but threshold three returns only 72. The fixed order (0,2,5,4,1,3) is a direct separating witness for the first bit versus the blind policy.

The production method partitions only on signals actually exposed and carries the possible timetables alongside the compatible diagnostic calendar set. The independent literal oracle constructs relative ages for each possible timetable, then groups observation branches by the exact input signal. It agrees over 720 informed orders, 76 eligible blind controls and 24 monitoring designs across those 76 orders (1,824 monitoring comparisons). Orders that fail with an informed policy cannot become feasible with less information. A separate witness control and two inherited tests also pass. This is a synthetic sensor-placement comparison, not a field deployment claim.

Run `python -B diagnostic_gap_flag.py` and `python -B -m unittest -v`. MIT. Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
