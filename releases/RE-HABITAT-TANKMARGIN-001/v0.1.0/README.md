# TankMargin — potable tank sizing in a habitat water ledger

Use this model to size the minimum potable tank and initial fill that keep every modeled day at or above an explicit reserve. It extends the HabitatWater closed-loop programme from forward auditing to inverse sizing, for a fixed sequence of available recovered water and deliveries. Provide one [available liters, consumed liters] pair per day. Recovered inflow must come from a schedule independently qualified for full demand service; this module does not size the wastewater tank, decide recovery schedules or qualify spacecraft hardware.

Inflow arrives first each day and any excess above capacity spills. Demand is then withdrawn and end-of-day volume must exceed or equal reserve. Going backward, the required pre-demand stock is tomorrow’s required opening volume plus today’s demand. Today’s minimum opening is the larger of reserve and pre-demand stock minus inflow. The minimum capacity is the largest required pre-demand volume. With these choices a forward pass establishes feasibility, and any smaller capacity violates at least one necessary bound. No anticipation of unknown future inflows is assumed; all data are fixed before solving.

Run `python -I -B tankmargin.py EXAMPLE.json`. The fixture is an illustrative batch-availability/outage trace, not ISS telemetry. `INVALID.json` exits 2. `python -B -m unittest -v` verifies against exhaustive independent forward enumeration over all 2,187 combinations of three-day water schedules and reserve levels plus a rational-number example.

The actual HabitatWater workflow and recovery assumptions are documented at https://github.com/mitty93-lang/TheRiversEra/tree/083d0c32f3c246541430a0f8fb4dbd7afb0ed60e/projects/habitatwater .

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
