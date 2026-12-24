# HomeGrid Workbook v0.2.0 — RE-GRID-001
**Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | The Rivers Era**

HomeGrid is an offline household energy accounting workbench for students and analysts comparing hypothetical generation, demand and stored-energy profiles. The full casebook combines interval range, shortfall, curtailment, reserve, duration, deadline and shared-capacity analyses from one input. It shows why separately feasible model scenarios can conflict when a shared starting stock is required. The original CSV replay stays included.

## Quick start

Python 3.10+ (standard library). Extract ZIP, then:

```sh
python -B homegrid_workbook.py casebook-example.json --summary
python -B homegrid_workbook.py casebook-example.json > casebook.json
python -B homegrid.py example-day.csv --summary
python -B -m unittest discover -v
```

The two fictional cases each report a modeled unmet-energy range of 0–2.1 kWh. At sampled capacity 5, their separate starting ranges [3,137/40] and [4,91/20] do not intersect. At sampled capacity 6 there is a shared range. These numbers are results under the supplied fictional assumptions, not physical equipment selection.

## Workbook data

One JSON object contains battery, capacities_kwh and scenarios. Battery fields are capacity, reserve, initial, charge_kw, discharge_kw, charge_eff and discharge_eff. Each scenario has name, intervals, checkpoints, unserved_budget_kwh, curtailed_budget_kwh, interval_shortfall_threshold_kwh, maximum_shortfall_intervals and maximum_shortfall_hours. Intervals carry unique names, hours and min/max demand/generation energy values. Checkpoints name a recorded interval and specify max_cumulative_unserved_kwh, min_stored_kwh and max_cumulative_curtailed_kwh. See casebook-example.json. Each scenario retains the named input boundary; the integrated runner reconciles each native capacity grid with the shared scenario result and rejects mismatches. The input hash is emitted with full and summary reports.

## Native operations

- homegrid.py: legacy CSV replay.
- uncertainty.py: interval envelope.
- reserve_boundary.py: exact zero-unserved boundary.
- shortfall.py: exact piecewise shortfall curve.
- checkpoints.py: lower deadline constraints.
- duration.py: interval count and duration.
- curtailment.py: joint shortfall/curtailment bounds.
- deadline_joint.py: joint deadline envelope.
- capacity_grid.py: sampled capacity intersections.
- scenario_capacity.py: shared multi-scenario intersections.
- homegrid_workbook.py: unified casebook and cross-check.

Each native JSON entry except reserve_boundary.py has a corresponding example; reserve_boundary uses uncertainty-example.json. The detailed historical WORKFLOW-REFERENCE.md and per-operation markdown explain accepted shapes and examples. The original documentation is in LEGACY-README.md. Run the full native regression suite; the included CASEBOOK-RESULT.json demonstrates actual output.

The model does not represent physical safety, equipment installation, controls, battery aging, temperature, protection, startup surges or grid switching. All supplied data are fictional. No live devices are contacted. Treat the exact rational analyses as mathematical results for the given ideal interval model, not field performance.

License: exact Synthicsoft attribution license for first-party material; original MIT grant preserved. See LICENSE-SYNTHICSOFT-ATTRIBUTION, LICENSE-LEGACY-MIT and NOTICE.
