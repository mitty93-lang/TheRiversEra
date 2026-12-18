# OrbitTieDiagnosticFreshnessWindow v0.1.0

A deferred orbital-storage check may expire even if the checklist has room for it. A telemetry opportunity, for example, can close while the operator continues down the order. This finite model measures the lifetime of an option, separately from how many deferred options can be held at once or how often the operator can return to them.

Use the ten synthetic calendars and six binary checks of [DiagnosticRetentionCapacity](https://github.com/mitty93-lang/TheRiversEra/tree/558ef6a34fe80240aa7ce40fd0ca3a2c12a063d0/releases/RE-SPACE-ORBITTIEDIAGNOSTICRETENTIONCAPACITY-001/v0.1.0). Every calendar has one correct reserve plan. A fixed global checklist advances one position after either a forward measurement or an unobserved pass. A just-passed item has age 1 at the next cursor. A passed check may be recalled while its age is at most the shelf-life window. A recall consumes one recall and one measurement, does not change the checklist cursor, and removes the stored option. Capacity is unlimited; only freshness is constrained. This age is checklist progress, not elapsed time.

| Recall cap | Window 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | 0 | 56 | 176 | 296 | 376 | 408 |
| 2 | 0 | 0 | 56 | 208 | 420 | 624 | 720 |

Counts are out of 720 fixed orders at a three-measurement cap. Even recalling twice cannot rescue any order at window 1 in this fixture. A window of two suffices for 56 orders with one or two recalls. At window five, two recalls still leave 96 orders that cannot guarantee a correct reserve plan. At window six, nothing expires and the independent previous one/two-recall ceilings reappear. For a concrete shortest-window witness, use the zero-based order 0, 1, 3, 2, 4, 5. Its guaranteed policy uses at most one recall and three measurements; the trace test verifies this in each calendar.

The production solver enumerates the state of compatible calendars, cursor, valid bank, and remaining measurement and recall budgets, discarding expired bits on each advance. An independent literal oracle jumps to the next forward observation or to a recall after a sequence of unobserved passes, keeping diagnostic IDs and explicit ages rather than bit sets. They agree on 10,080 fixed-order, recall-budget, shelf-life combinations. The code is standard-library Python; the original fixture logic and tests are included unchanged. This finite synthetic result concerns admitted policies in the stated model, not measured telemetry behavior.

Run `python -B diagnostic_freshness.py` to reproduce the table and `python -B -m unittest -v` for all tests. MIT. Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
