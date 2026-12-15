# OrbitCapacity

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra

Compute the least integer capacity for fixed initial energy and fixed demand in a lossless spilling reservoir.

Reference main: `cf727386a44ce62e289463ba27af10cd2e2a2dca`. Pass JSON on stdin to `python main.py`. Example inputs and expected outputs are in cases.json. Run `python test.py`.

Let net energy for a step be generation minus demand. If any prefix of net energy plus the initial state is negative, no capacity can avoid failure. Otherwise, the least capacity is the maximum of the initial state and the largest cumulative net-energy drawdown from an earlier peak. This follows by expanding the recurrence with its capacity clamp. The simulation oracle checks every candidate capacity up to the initial state plus all positive net energy. It verified 46,875 schedules. The ideal model assumes integer energy, a fixed per-step load, lossless storage and spill.

Run python -m unittest -v and rebuild with python package.py OUTPUT.zip.
