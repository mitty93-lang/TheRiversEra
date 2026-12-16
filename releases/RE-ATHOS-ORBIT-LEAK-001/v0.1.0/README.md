# OrbitLeak v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra

Size integer storage with a fixed parasitic drain per step, conversion losses and generation disruptions.

ATHOS finite storage research. Input [maximum budget, charging percent, discharging percent, nonempty list of [generation, demand, minimum ending charge, maximum charge increase, drain, modes]]. Use nonnegative integers with budget through 10000. A mode is [positive weight, reduced generation at most normal, recovery gap]. Each step runs normally for zero weight or uses one listed mode. After using a mode, its own gap specifies how many normal steps must pass before another mode. Zero allows consecutive modes. The horizon starts available and requires no terminal recovery. Total weight cannot exceed budget. Output [least initial charge, least capacity] for every budget from zero through maximum. Demand precedes spill. Only surplus can charge storage and its contribution is capped at the specified increase per step. Efficiencies are integers from 1 to 100. Discharge has no rate limit. Drain is an absolute storage-side load after conversion and before the capacity clamp, independent of energy level.

Proof. For shortage d, the smallest integer withdrawal w delivering at least d satisfies w times discharge percent ≥ 100d, hence w is the ceiling of 100d divided by discharge percent. For surplus s the stored increment is the smaller of the charge limit and the floor of s times charge percent divided by 100. Negate this increment for surplus or use the withdrawal for shortage. Add the drain in either case to obtain the effective deficit. These step increments are independent of starting energy before the capacity clamp. Expanding the capacity clamp gives the minimum of initial charge minus prefix deficit and capacity minus every suffix deficit including the empty suffix. Adding the endpoint charge target to each deficit gives necessary and sufficient bounds. Maximize over endpoints and allowed schedules. The full prefix is a suffix of itself, so the capacity bound covers initial charge. Keep independent maxima for prefix and suffix deficits at each exact weight and remaining recovery time. A normal step reduces remaining recovery by one down to zero, a mode requires zero and sets the full gap, and the suffix may restart at zero. Future choices depend only on weight and remaining recovery so each maximum propagates exactly. Any prefix can finish normally. Take cumulative maxima over weight to answer every budget. With B budget, R maximum recovery gap, N steps and M modes, time is O((B+1)(R+1)(N+M)) and state space O((B+1)(R+1)).

## Quick start

Run `python main.py` with Python 3 and paste this JSON on standard input, then send EOF.

`[0, 50, 80, [[6, 1, 0, 5, 1, []], [0, 4, 0, 0, 1, []]]]`

Expected JSON output is `[[5, 6]]`. Invalid input exits with code 2. The tool runs offline using the Python standard library. The examples are synthetic. Run `python test.py` to check the ordinary, invalid and regression fixtures and attribution. Rebuild with `python package.py OUTPUT.zip`.
