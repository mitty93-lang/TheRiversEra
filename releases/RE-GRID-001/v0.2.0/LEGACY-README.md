# HomeGrid Replay v0.1.0

**The Rivers Era | Household energy planning | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC**

HomeGrid Replay estimates how much load a household generation profile can serve during an outage, with or without a battery. Enter meter readings or explicitly labeled assumptions. The tool reports unserved demand, surplus generation, conversion losses and battery energy remaining for every interval. It runs offline, reads only the CSV you provide, and has no device-control commands.

## Quick start

```sh
python homegrid.py example-day.csv --summary
python -m unittest -q
```

Requires Python 3.10 or newer; standard library only. The example gives **9.39 kWh** unserved, versus **16.77 kWh** for the same demand and generation without a battery. The battery supplies **7.38 kWh** of otherwise unserved demand. Neither scenario meets every interval's load. See the complete [result](EXAMPLE-RESULT.json).

## Inputs and assumptions

CSV columns: `interval,hours,demand_kwh,generation_kwh`. Labels are unique; rows run in file order. Energy columns are total AC energy over each interval, not instantaneous power. When preparing a measured file, align meter periods, fill gaps only from attributable evidence, and avoid intervals that hide significant variation within the step.

The example uses four **synthetic** intervals. Their demand sums to 10,500/365 ≈ 28.77 kWh, based on the national annual average cited by the [U.S. Energy Information Administration](https://www.eia.gov/energyexplained/use-of-energy/electricity-use-in-homes.php). The hourly distribution, generation, and battery power and energy limits are scenario assumptions, not measurements. The default 85% round-trip efficiency is an illustrative benchmark drawn from a [national-laboratory modeling study](https://www.nrel.gov/docs/fy22osti/79769.pdf#page=17). It is split equally between charge and discharge so their product is 0.85. Substitute measured or manufacturer values for a specific battery.

Options: `--capacity`, `--reserve` and `--initial` in stored kWh; `--charge-kw` and `--discharge-kw` in AC kW; `--charge-eff` and `--discharge-eff` as fractions (greater than zero and at most one). Defaults are 10 kWh capacity, 2 kWh reserve and initial energy, and 3 kW in each direction. Set both capacity and reserve to zero to run without storage. Starting stored energy is an explicit scenario resource; identical comparisons should start at the same initial energy. No grid imports or exports are modeled.

## How dispatch and verification work

1. Generation serves concurrent demand first.
2. Excess generation charges the battery within the charge power limit and vacant capacity. Remaining energy is curtailed.
3. When generation falls short, the battery discharges up to the output power limit and available energy above reserve. Remaining deficit is unserved.
4. Every interval checks generation + initial storage = served demand + curtailment + conversion loss + final storage. The JSON includes the residual and the largest absolute interval residual.

This is a time-stepped energy budget, not an installation plan. It does not model subinterval peaks, electrical protection, battery aging, temperature, or control-system behavior. Use representative interval durations and account for those factors before using results for equipment selection.

Original code and examples: MIT.
