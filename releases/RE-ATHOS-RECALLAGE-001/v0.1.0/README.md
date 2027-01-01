# RecallAge v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra | https://github.com/mitty93-lang/NULLIFY

[NULLIFY Attribution License 1.0](LICENSE) · LicenseRef-NULLIFY-Attribution-1.0

Compute the minimum storage lifetime for exact ATHOS classification with delayed binary observations.

Use 1 to 64 binary row strings in rows with 1 to 6 columns, one integer per row in labels (0 to 63), and 1 to 16 possible schedules in gaps. Each schedule and service list contains one integer per column from zero to one million. Choose integer budgets 0 ≤ recalls ≤ reads ≤ column count. At each position, read immediately or store the observation. Both advance time by the scheduled gap. A recall uses one read and one recall, costs service time and removes the stored observation. Lifetime includes completion time. Only observed bits are visible. Return null if no policy can always determine the label.

The worst age of a saved bit is the maximum elapsed gap sum since storage plus intervening and current service times. The policy cannot branch on the schedule, so every possible schedule reaches the same node for any fixed row. Minimize over actions and maximize over observation outcomes and completion ages. A uniform label requires no queries. Constant queries cannot improve information or time. Every transition advances the cursor or spends a read, proving the recurrence by induction.

Run python main.py with one UTF-8 JSON document on standard input, up to 8 MiB. Duplicate keys or invalid input return status 2. Use Python 3.12 with its standard library. Run python test.py for fixtures and python package.py rebuilt.zip for reproduction.

Example input

```json
{"rows": ["0", "1"], "labels": [1, 2], "gaps": [[1]], "service": [0], "reads": 1, "recalls": 0}
```

Expected output

```json
{"lifetime": 0}
```
