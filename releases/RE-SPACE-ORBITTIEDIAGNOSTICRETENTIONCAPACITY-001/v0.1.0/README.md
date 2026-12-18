# OrbitTieDiagnosticRetentionCapacity v0.1.0

A storage operator can put off a checklist item, but holding that option can require keeping a test channel available. This is a capacity question distinct from how many times the operator can return to a passed item. We use one abstract slot per retained check; this measures scheduling capacity, not physical memory or observed hardware behavior.

In the same ten-calendar, six-check fixture as [DiagnosticRecallBudget](https://github.com/mitty93-lang/TheRiversEra/tree/afef437d3b109fd64270210f527f1c9c55c98af9/releases/RE-SPACE-ORBITTIEDIAGNOSTICRECALLBUDGET-001/v0.1.0), each calendar has one correct reserve plan. Fix a global order. Passing a check reveals no answer. The operator can discard it or store it in an available slot, evicting an existing check if needed. Eviction is permanent. Recalling a stored check frees its slot and consumes one recall and one measurement, without moving the scan pointer backward. Only the current check or a retained check can be measured. An adaptive decision may depend on observed answers, never on a latent observation.

| Recall cap | 0 slots | 1 slot | 2 slots | 3 slots | 4 slots |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | 180 | 408 | 408 | 408 |
| 2 | 0 | 180 | 552 | 720 | 720 |

Each count represents the fixed orders of 720 that guarantee the right plan with at most three measurements. At one slot, buying a second recall makes no order newly feasible. At two slots, moving from one recall to two recovers 144 orders. Three slots and two recalls make every order succeed in this instance. Unlimited retained options from the predecessor gave 408 and 720 at one and two recalls respectively; those ceilings are achieved here without holding all six tests.

The production state records candidate calendars, scan pointer, retained set, and remaining measurement and recall budgets. Its leaf and branching conditions are exact. The independent oracle jumps directly to a chosen forward question and considers all retained subsets of the old bank plus crossed checks before any outcome is observed. Carrying an extra option is harmless if a free slot remains. It also considers each held check as the next recalled question. The two representations agree on 7,200 order/cap combinations. A separate literal trace checks every outcome of one witness for the measurement, recall and slot budgets.

Run `python -B diagnostic_retention.py` or `python -B -m unittest -v`. The source is standard-library Python; the earlier diagnostic source and its test are included unchanged. Uses a finite synthetic model, not a hardware guarantee. MIT. Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
