# OrbitReserve v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

Input [capacity Wh, signed changes Wh]. Find the minimum initial energy for an ideal lossless orbital reservoir with excess generation spilled. Work backwards from zero final requirement. Each prior state must cover the remaining need minus the next change. A need above capacity is impossible.

Python 3.10+ standard library. PowerShell example from this folder

    '[6, [-2, 4, -6]]' | python main.py
    python test.py

Expected JSON output

    4

See cases.json for input/output pairs. A null expected result means invalid input and exit code 1. Offline engineering candidate for TheRiversEra.
