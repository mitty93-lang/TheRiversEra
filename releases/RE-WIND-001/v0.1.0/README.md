# WindCurve v0.1.0

**The Rivers Era · Renewable-energy modeling · RE-WIND-001**

See how an assumed wind resource and a specified turbine power curve combine into an energy estimate. WindCurve accepts a local table of observed durations at wind speeds or an illustrative Weibull distribution. It reports what the inputs actually cover, gross and adjusted energy, and the duration below cut-in or at cut-out.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Run both examples

```sh
python windcurve.py reference-weibull.json
python windcurve.py short-duration.json
python -m unittest -q
```

Enter wind speeds in m/s at the height relevant to the curve, points as `[speed,power_kW]` and durations as `[speed,hours]`. The first curve speed is cut-in and the final one is the exclusive cut-out. The table is linearly interpolated between points; outside the interval output is zero. When a duration table does not cover the selected period, the missing hours are reported and the tool does not extrapolate those hours. Rating for the computed capacity factor is the maximum supplied curve power. Enter availability and other loss as fractions; the model applies them multiplicatively.

For Weibull input, enter the shape and scale, not the mean wind speed. The calculation assigns the exact Weibull probability mass of each finite speed cell to the power at its midpoint. It splits at all curve knots and checks the result again at twice the cell resolution. Gross and adjusted energy estimates do not account for measured site conditions, complex air-density effects, wakes, terrain, grid restrictions or component reliability.

## Evidence and example data

- The [DOE Small Wind Guidebook](https://www.energy.gov/cmei/systems/windexchange/small-wind-guidebook) describes combining wind-speed frequencies and a turbine power curve for energy calculations. The [NREL SAM wind model reference](https://www.nrel.gov/docs/fy14osti/60570.pdf) documents the Weibull resource option.
- The illustrative 5 MW curve adopts 3, 11.4 and 25 m/s cut-in, rated and cut-out milestones documented for the [NREL reference turbine](https://www.nrel.gov/docs/fy19osti/72760.pdf#page=11). Intermediate powers, distribution parameters, duration rows and losses here are explicit teaching assumptions, not the reference turbine's measured curve or a real site measurement.
- The independent closed-form check integrates a deliberately simple piecewise-linear curve against exponential wind speeds (Weibull shape one). The duration check separately calculates exact observed-period arithmetic.

See the included result JSON files and test record. Python 3.10+ and MIT source. Rebuild with `python package.py rebuilt.zip`.
