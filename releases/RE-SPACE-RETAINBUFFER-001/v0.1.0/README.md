# RetainBuffer v0.1.0

Estimate how finite charge and discharge power, conversion losses, and storage retention limit the continuous load a periodic orbital energy profile can support. Give the tool a cycle of generation intervals and battery constraints; it returns the highest feasible milliwatt-grid load, the first failing load, and an exact energy ledger at the boundary.

```sh
python -I -B retainbuffer.py EXAMPLE.json
python -B -m unittest discover -v
```

Use segments [duration seconds, generation watts, retention fraction]. Add gross capacity and protected reserve in joules, bus-side charge/discharge limits in watts and two efficiency fractions. Retention is a discrete fraction applied to usable carryover at the beginning of its interval; the protected reserve is excluded. This model does not predict continuous intra-step leakage, usable battery life, real orbital loads, or thermal behavior.

The integrated model combines [EclipseBuffer's power and efficiency path](https://github.com/mitty93-lang/TheRiversEra/tree/main/projects/eclipsebuffer) with [RetentionLoop's periodic carryover](https://github.com/mitty93-lang/TheRiversEra/tree/main/projects/retentionloop). It first clips bus charging and rejects excess discharge. Then each interval applies an affine forward map to previous usable stock. Every rotated prefix gives a lower bound on its initial state. With retention products at most one, failing the full-period test at that minimum implies every larger initial state fails. Conversely the rotated minima form a periodic witness by the backward clipped recurrence; admitted energy minus leakage and storage-side surplus balances exactly. Feasibility is monotone in load, so bisection can test the greatest value on the grid. An independent forward saturation-branch enumeration checks 5,000 cases.

The [NASA historical ISS planning reference](https://ntrs.nasa.gov/citations/20050192330) supplies the illustrative 55-minute daylight and 35-minute eclipse durations. Storage, source and retention values are illustrative, not ISS measurements. In this example, interval carryover loss drops modeled sustained load from 672.030 W to 670.547 W, with 670.548 W infeasible. The independent two-interval energy balance finds the same boundary.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
