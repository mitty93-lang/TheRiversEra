# AirLoop Planner v0.1.0

## About

AirLoop Planner estimates how CO₂ varies in a well-mixed indoor room as the number of occupants and outdoor airflow change. Researchers and facilities teams can compare a fixed outdoor-air baseline with a staged plan before collecting field readings. The tool reports end and peak CO₂, the mean across the plan, and how long the model exceeds a threshold you supply. It works offline with inputs you can inspect and adjust.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Licensed under MIT. Python 3.10+; no additional packages.

## Quick start

```sh
python airloop.py example.json
python -m unittest -v
```

The same 90-minute occupancy pattern ends at about **861.27 ppm** with the example's fixed airflow and **704.66 ppm** with its staged airflow. The example threshold is an arbitrary comparison value. Inspect `example-output.json` for the time series at stage boundaries and calculated threshold crossings.

## Input and output

- Supply the room volume in `m3` or `ft3`, initial and outdoor CO₂ in ppm, and a comparison `threshold_ppm`.
- Give `baseline_airflow` and every stage's `airflow` as **outdoor** air in `m3/h`, `L/s` or `ACH`. Recirculated air does not count as outdoor airflow.
- Stages are sequential. Each has `id`, `minutes`, `occupants`, `generation_ml_s_person` and `airflow`. One per-person rate is applied throughout each stage; use inputs appropriate for the occupants and activity. The template uses illustrative values, not recommended ventilation targets.
- The baseline reuses the same stage durations and occupancy with one fixed airflow. The staged case uses the specified airflow for each stage. Both carry the previous stage's endpoint into the next. Results include `cumulative_ppm_hours` (area under the concentration curve), `time_weighted_mean_ppm`, and exact modeled threshold time per stage.
- Bad units, duplicate stage IDs or JSON keys, nonfinite fields, volumes outside 1–500,000 m³, converted airflow above 300 ACH, horizons above 168 hours, or modeled concentrations above the dilute-tracer bound of 10,000 ppm stop with exit 2.

## Assumptions, evidence, and qualification

The solver integrates `dC/dt = s + k(C_out − C)` for each piecewise-constant stage, with `C` and `C_out` in ppm, `k = Q/V` in reciprocal hours, and `s = 3600 × occupants × generation_mL/s/person / V` in ppm/hour. The zero-flow branch integrates generation directly; small flow preserves numerical precision without subtracting nearby exponents. Concentration is uniform; assumed outdoor CO₂ is constant. The tool does not model stratification, site airflow measurements, recirculation removal, chemical processes, or infectious exposure. It is a mass-balance planning tool, not health advice or ventilation certification.

[NISTIR 6729, State-of-the-Art Review of CO₂ Demand-Controlled Ventilation Technology and Application](https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6729.pdf#page=12) supplies the well-mixed single-zone reference. Verification includes an independent closed form, an independently sampled numerical integrator, exact zero-flow growth and first-order decay, units, threshold crossings, malformed scenarios, and an end-to-end CLI run. `sha256sum -c SHA256SUMS` checks packaged files.

From this folder, rebuild the release archive with `python package.py ../AirLoopPlanner-v0.1.0.zip`.
