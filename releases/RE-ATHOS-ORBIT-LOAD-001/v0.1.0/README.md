# OrbitLoadCeiling

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra

Find the largest feasible constant integer energy demand per step for an ideal bounded reservoir. Accepts [capacity, initial, signed changes]. Feasibility decreases monotonically with demand.

Pass JSON to python main.py. Run python test.py for the fixtures in cases.json.

The search bound follows from the first step. A demand above initial energy plus first-step generation immediately fails. For each fixed schedule, increasing demand can only decrease stored energy by induction through the capacity clamp. The solver binary-searches the feasible prefix. The independent oracle enumerates every demand in the tested range across 9,375 schedules.

Example: pass `[6,6,[2,2]]` to standard input. The result is `5` energy units per step. Run `python test.py` and `python -m unittest -v`. Rebuild the archive with `python package.py OUTPUT.zip`.
