# OrbitTieDiagnosticRecallBudget v0.1.0

A storage operator reads a checklist in a fixed order. Some checks can be postponed until later readings clarify which result would be useful. This work measures how many orders gain the ability to guarantee the right reserve plan if the operator can go back once or twice.

Use the same ten synthetic calendars, six deterministic checks and three reserve plans as [DiagnosticAdaptivityGap](https://github.com/mitty93-lang/TheRiversEra/tree/4b24799bb4fdbacc6f8bb8a351de59a5bb640fae/releases/RE-SPACE-ORBITTIEDIAGNOSTICADAPTIVITYGAP-001/v0.1.0). Every calendar has one zero-loss action. Moving forward without observing a diagnostic is free. A passed diagnostic can later be measured once; that consumes one diagnostic and one recall on that realized path. A measured diagnostic cannot be reused. Recalling does not rewind the scan pointer. Success means zero loss in every possible calendar.

| Check cap | No recalls | One recall | Two recalls |
| --- | ---: | ---: | ---: |
| 2 | 0 | 0 | 0 |
| 3 | 0 | 408 | 720 |
| 4 | 720 | 720 | 720 |

Numbers count qualifying orders among all 720. For order 0, 1, 2, 3, 4, 5, start with check 0. If it says no, pass 1 and 2 and measure 3. If 3 also says no, recall check 1: a no gives plan 1, a yes gives plan 0. Every branch of the printed witness takes no more than three checks and one recall. At cap three exactly 312 orders need two recalls. Two checks remain impossible because unrestricted adaptivity also needs three.

The production solver recurses on remaining candidate worlds, scan pointer, deferred-check set, and both budgets. The independent oracle uses the literal ten rows and models only measurements: it jumps forward and banks every crossed check, or selects a previously deferred check using one recall. Both children must be solvable and a leaf must select a plan correct for every remaining calendar. The comparators agree over all 6,480 order, cap and recall-budget combinations. A separate test traces the explicit witness through all ten worlds and checks budgets. Exact finite example, not orbital hardware measurements or a general claim that two recalls always suffice.

Run `python -B diagnostic_recall.py` and `python -B -m unittest -v`. The original diagnostic and its independent test are included unchanged. Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
