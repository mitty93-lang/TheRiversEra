# OrbitTieDiagnosticPhasePairService v0.1.0

## Do the paired phase changes still need faster service?
No, in this finite example. For each of the previous frontier pairs (phases 2+4, 3+4, and 3+5), the exact feasible order set is unchanged when diagnostic 4 takes zero, one, or its original two service ticks. Each retains the incumbent 66 orders and adds six. This contrasts with the single-phase result, where shortening diagnostic 4 service was necessary for the tested phase preference reversal. Timetable changes and service upgrades are distinct interventions.

We compare the three established frontier pairs at three service levels, rather than claiming all possible phase pairs or service profiles. Use the established three calendars and 76 reference orders; one flipped and one missing threshold flag, three inspections, two recalls, six-tick retention. Independent row/history and relative-age oracle comparisons: 760 across the incumbent and nine alternatives. CLI: `python diagnostic_phase_pair_service.py`; tests: `python -m unittest -v`. Earlier PhasePairs: 5f01324625327c99dbdd1b683e90b0db78713188.

Adam Joseph Rivers, CEO and Founder, Synthicsoft Labs LLC. MIT source. Synthetic planning model only.
