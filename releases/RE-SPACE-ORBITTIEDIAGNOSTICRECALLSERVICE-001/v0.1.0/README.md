# OrbitTieDiagnosticRecallService v0.1.0

Being able to return to a telemetry check does not mean you can finish it before the option expires. This model isolates the price of elapsed recall service time: an inspection uses the same unit check budget as before, and a recall also advances the clock by its service duration before the result becomes available.

Use the ten-calendar fixture and six-gap timetable of [DiagnosticCalendarGaps](https://github.com/mitty93-lang/TheRiversEra/tree/7c07599f06468f052dabddae85d0b094f9652d36/releases/RE-SPACE-ORBITTIEDIAGNOSTICCALENDARGAPS-001/v0.1.0). The operator chooses from three reserve plans, with one correct choice per calendar. The checklist order is fixed in advance; inspection and recall choices can depend on already observed answers. Forward advances take their specified gaps; a passed check is dated at its current cursor. The operator may recall it only if service finishes at age four ticks or less. Recall keeps the cursor fixed, consumes one check and one recall, and the time it takes ages all other retained checks. We set three total checks and two recalls per realized path.

| Recall service duration | Long gap after position 1 | After position 3 | After position 6 |
| ---: | ---: | ---: | ---: |
| 0 ticks | 348 | 36 | 288 |
| 1 tick | 164 | 36 | 132 |
| 2 ticks | 56 | 12 | 56 |
| 3 ticks | 0 | 0 | 0 |

The table counts successful fixed orders out of 720, always guaranteeing the correct plan in all ten calendars. Every base timetable still has its nine-tick forward duration. Added recall service time depends on the chosen path. A one-tick latency changes two schedules materially while the middle-gap schedule remains at 36. By three ticks this fixture cannot support any of the tested checklists. These are synthetic decisions about option expiry, not measured telemetry latencies or operational reliability.

The exact recurrence tracks surviving calendars, scan cursor, absolute clock, dated entries and remaining budgets. It requires a successful continuation for both possible readings. A separate literal oracle jumps to observations, tracks relative ages instead of absolute timestamps, and validates all 8,640 service-duration/gap/order combinations. A trace validates every world of a two-tick witness with both work budgets and absolute completion timestamps, and confirms invariance when all times double. The two original diagnostic tests also run unchanged.

Run `python -B diagnostic_recall_service.py` and `python -B -m unittest -v`. Standard-library Python. MIT. Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
