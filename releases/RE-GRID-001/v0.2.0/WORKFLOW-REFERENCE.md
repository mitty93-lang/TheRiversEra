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

## Meter-range envelope — RE-GRID-001

HomeGrid Replay now accepts independent minimum/maximum demand and
generation for each fixed interval. The original battery balance runs
at the low-demand/high-generation corner and high-demand/low-generation
corner. Stored energy is monotone in prior stock and net generation:
surplus charging and deficit discharge each implement clipped monotone
state maps. Unserved demand is monotone in demand deficit and inversely
monotone in available stored energy. Therefore the two corners bound
every admissible independent interval trajectory under the same ideal
battery assumptions, including aggregate unserved energy. Results use
the original floating-point solver; they are not certified numerical
interval arithmetic.

    python -B uncertainty.py uncertainty-example.json
    python -B -m unittest -v test_uncertainty test_homegrid

Example models final storage between 1 and 2.133333 kWh and unserved
energy between 0 and 2.1 kWh. Independent exact rational recurrence
enumerated 8,192 corner trajectories across 32 fictional scenarios,
with every interval storage and unserved bound matching. All ten native
tests passed. The first run lacked the existing example-output file; the
exact source copy was restored and the original CLI regression passed.
Original homegrid.py SHA-256
fad5789ecb5cc432c0567ed4c86f923b1f4800e074106e78aa0021169200cbda
is preserved (see package manifest; native source governs). No real
physical installation, safety recommendation, island control, or
electricity dispatch command. The input ranges are user-supplied
assumptions and do not imply independent data measurements.

## Zero-unserved initial boundary — RE-GRID-001

The worksheet now computes the exact minimum initial stored energy compatible
with zero unserved modeled demand in the best and worst corners of an
independent rectangular interval range. The best corner establishes whether
any trajectory works; the worst establishes whether every trajectory works.
It also returns the suffix boundary at each interval start. A deficit larger
than the modeled interval discharge rating or a required stock above modeled
capacity has no feasible starting stock. Backward propagation uses exact
decimal rational values: a deficit adds its conversion-adjusted energy to
the required ending stock, and a surplus subtracts its capped charging gain
down to the reserve floor. Monotonicity follows the prior envelope's clipped
state maps. The result is a boundary in fictional passive energy accounting,
not a machine setpoint, installation, or safety instruction.

    python -B reserve_boundary.py uncertainty-example.json
    python -B -m unittest -v test_reserve_boundary test_uncertainty test_homegrid

The supplied scenario has a best-case boundary of 1 kWh, evening suffix
8/3 kWh. The worst case is infeasible because the evening interval's
shortfall exceeds the modeled discharge rate. Independently enumerated
16,384 forward endpoint trajectories over 32 cases and half-kWh initial
stock grids; the original envelope independently checks 8,192 trajectories.
All 12 actual tests passed. Previous exact 12,877-byte parent archive
SHA256 8ffd2f3e31d2e5ef8ad56902c9bfe10d280d98a64d368e9b2e7043d21936320e
included intact; original license preserved and new first-party source under
included attribution license.

## Initial-stock versus cumulative shortfall curve

The new exact rational curve traces initial stored energy to final stored
energy and cumulative unserved load at each best/worst independent
meter-range corner. It solves the minimum initial stock in the model that
satisfies a supplied total shortfall budget rather than demanding zero
shortfall. Each charge/discharge interval is piecewise affine; whenever
the prior stock crosses the saturation or discharge threshold a breakpoint
is inserted and transformed exactly; collinear points may be removed.
The monotone cumulative shortfall is inverted by exact linear interpolation.
No physical battery setpoint, electrical design, safety or dispatch output.

    python -B shortfall.py shortfall-example.json
    python -B -m unittest -v test_shortfall test_reserve_boundary test_uncertainty test_homegrid

Example: budget 3/2 kWh, best-case minimum initial 1 kWh; worst-case
boundary 8/3 kWh with irreducible 1 kWh loss from the assumed interval
rating. Independent 45,056 forward corner paths, 32 curve cases, and
parent tests (16,384 reserve and 8,192 envelope) verify boundary and all
piecewise interpolation. Fourteen tests passed. Exact parent ZIP
28048 B SHA256 d414e96494c506d3717185e8f86db1f8ef578c7f479dedcc48e4caa1e0cd126c
embedded intact; licenses preserved. This is a private passive modeled
household energy worksheet.

## Multiple deadline budgets and stored-energy constraints

The new exact worksheet accepts checkpoints at named interval ends. Each
checkpoint limits cumulative unserved demand and requires a minimum
remaining stored-energy quantity in the idealized model. It reports the
minimum initial modeled stock satisfying all checkpoints in the best and
worst rectangular range trajectories, the binding constraints and any
individually infeasible bounds. This permits comparison of illustrative
energy-accounting scenarios with intermediate deadlines, rather than a
single end-of-day shortage budget.

    python -B checkpoints.py checkpoint-example.json
    python -B -m unittest -v test_checkpoints test_shortfall test_reserve_boundary test_uncertainty test_homegrid

For every checkpoint, invert the exact prefix shortfall curve and
prefix storage curve; their monotonicity in initial stock makes each
feasible set an upper interval. Intersect all of those intervals by taking
the greatest lower endpoint, or report infeasibility if one constraint
cannot be met. Both best and worst trajectory corners are simultaneously
attainable by assumption. Example best minimum 41/30 kWh and worst minimum
67/18 kWh, with evening modeled stored-energy requirement binding.
Independent rational endpoint enumeration checked 31,488 new forward
paths over 32 modes and all prior cases; 16 tests passed. The exact
46,794-byte prior checkpoint SHA256
e3a584807155e62a5db9dc03df21b8176e63ba245957e7b651c6a7681f8c931a
is embedded intact. Passive fictional worksheet, no real equipment,
installation, dispatch or physical qualification; private candidate.

## Modeled shortfall interval and duration budget

A household meter scenario can distinguish an energy shortfall tolerance
from the number and total length of modeled intervals when that tolerance
is exceeded. Specify an AC shortfall threshold per interval, a maximum
count and maximum combined interval hours. The worksheet finds the exact
minimum initial modeled stock in each worst/best corner trajectory, and
shows the full step curve and irreducible count and duration. Entire
interval durations are counted when the modeled total shortfall exceeds
the threshold; subinterval outage length is not measured.

    python -B duration.py duration-example.json
    python -B -m unittest -v test_duration test_checkpoints test_shortfall test_reserve_boundary test_uncertainty test_homegrid

For each interval, required battery contribution is deficit minus its
allowed shortfall, floored at zero. If the modeled interval output bound
is insufficient, no starting-stock solution exists for that interval.
Otherwise invert the monotone incoming-stock curve for the exact
threshold-crossing. Collect all crossings to evaluate whole-interval
count and duration budgets; first feasible crossing is the minimum
stock within this idealized accounting model.

Example per-interval allowance 1/2 kWh, count and hours budget zero.
Best corner succeeds at 1 kWh initial stock; worst corner has one
irreducible one-hour interval and is infeasible in this accounting model.
61,952 independent rational forward paths, 64 corner/budget modes, and
all previous cases matched; 18 tests passed. Prior 70,244-byte deadline
budget parent SHA256 585a95a6f267915a724f04dd1adbd3191f969684f2b543e535ebd8a258e3c751
preserved intact. Private worksheet based on fictional meter ranges,
no equipment specification, control, physical safety or actual outage.

## Joint curtailment and shortfall envelope
[Curtailed surplus](CURTAILMENT.md) computes a passive exact feasible stock interval under both budgets.

[Exact joint multi-deadline constraints](DEADLINE-JOINT.md) intersects
all modeled stored-energy, unserved and curtailment constraints across
multiple deadlines, identifying binding and conflicting limits.

[Sampled capacity alternatives](CAPACITY-GRID.md) compares the joint deadline constraints across candidate capacities.

[Common capacity comparison](SCENARIO-CAPACITY.md) intersects independent scenario envelopes.
