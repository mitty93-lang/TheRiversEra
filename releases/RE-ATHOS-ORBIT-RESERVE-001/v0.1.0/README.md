# OrbitReserve v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

Input [capacity Wh, signed changes Wh]. Find the minimum initial energy for an ideal lossless orbital reservoir with excess generation spilled. Work backwards from zero final requirement. Each prior state must cover the remaining need minus the next change. A need above capacity is impossible.

Python 3.10+ standard library. PowerShell example from this folder

    '[6, [-2, 4, -6]]' | python main.py
    python test.py

Expected JSON output

    4

See cases.json for input/output pairs. A null expected result means invalid input and exit code 1. Offline Python utility for TheRiversEra.

## Qualification

Engineering source commit `c340a1a8dae4f2465919d9ff5ea7d0203804fd59`. Run `python -m unittest -v` from this folder. Build a byte-identical archive with `python package.py OUTPUT.zip`. The fixtures are synthetic.

For capacity C and next-step reserve r, a previous state s can satisfy min(C, s+d) >= r exactly when s >= r-d, provided r <= C. The minimum nonnegative reserve is max(0, r-d). Applying this backward from final reserve zero yields the minimum feasible start or impossibility if an intermediate requirement exceeds C. The independent forward oracle checks every start for 15,625 schedules.
