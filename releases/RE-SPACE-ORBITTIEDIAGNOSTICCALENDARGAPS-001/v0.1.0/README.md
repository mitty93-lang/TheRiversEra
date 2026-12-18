# OrbitTieDiagnosticCalendarGaps v0.1.0

A checklist may reach its next item long after the previous one. A deferred diagnostic can become unavailable while the schedule is waiting, even if the checklist position barely changes. This finite storage-planning example isolates where a pause is placed, while keeping the total observation horizon fixed.

Use the ten synthetic calendars and six binary checks of [DiagnosticFreshnessWindow](https://github.com/mitty93-lang/TheRiversEra/tree/7618c6fc1bde342691e34e641325358f35727862/releases/RE-SPACE-ORBITTIEDIAGNOSTICFRESHNESSWINDOW-001/v0.1.0). There is one correct reserve plan per calendar. Six forward advances have fixed timestamps and three inspections are allowed per path, of which at most two may be recalls. Deferring a check gives away no answer. An option remains recallable if at most four scheduled ticks have elapsed, including age exactly four. A recall consumes an inspection and does not move the cursor or add extra elapsed time. This deliberately isolates travel between opportunities from measurement duration.

Five of the gaps are one tick and one gap is four ticks, for total elapsed time nine in every case. Move the long gap through the six possible forward advances while leaving all other model inputs unchanged:

| Long gap after position (one-based) | 1 | 2 | 3 | 4 | 5 | 6 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fixed orders with a correct plan in all calendars | 348 | 192 | 36 | 36 | 144 | 288 |

There are 720 possible fixed orders. Putting the same pause after position 1 rather than 3 raises feasible orders from 36 to 348 with no change in total time, shelf life, or budget. The earlier model counted index advances; this one assigns elapsed time to each gap. In the illustrated model, the counts do not rank real-world schedules without a separate measurement and timing model.

The production recurrence uses a deadline mask for each cursor and a bit set of retained diagnostic positions. The independent literal direct-jump oracle models timestamps and row-level outcomes, enumerates possible observations after any series of unobserved passes, and compares all 4,320 order/timetable combinations. A second test checks explicit policy traces in all ten calendars for each gap, including recall at the exact deadline and invariance under doubling all times and shelf life. Two retained predecessor tests also execute. Standard-library Python.

Run `python -B diagnostic_calendar_gaps.py` and `python -B -m unittest -v`. MIT. Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
