# RecallFIFO v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra | https://github.com/mitty93-lang/NULLIFY

[NULLIFY Attribution License 1.0](LICENSE) · LicenseRef-NULLIFY-Attribution-1.0

Compute minimum observation lifetime for exact ATHOS classification with a first-in, first-out recall queue.

Use 1 to 64 binary row strings in rows with 1 to 6 columns, one integer per row in labels (0 to 63), and 1 to 16 possible schedules in gaps. Each schedule and service list contains one integer per column from zero to one million. Choose integer budgets 0 ≤ recalls ≤ reads ≤ column count. At each position, read immediately, discard or store the observation. All advance time by the scheduled gap. A recall uses one read and one recall, costs service time and removes the stored observation. Lifetime includes completion time. Only observed bits are visible. Return null if no policy can always determine the label. Set slots to an integer from zero through the column count. A saved observation occupies one slot until recalled. No eviction is allowed. Only the oldest stored observation can be recalled. Even a constant recall can be useful to expose the next queue item. Minimize over legal actions and maximize over bit outcomes. A recall costs its service time plus the intervening services and the largest elapsed gap sum across schedules when computing its age. Each step advances the cursor or uses a query, giving a finite exact recursion.

Run python main.py with one UTF-8 JSON document on standard input, up to 8 MiB. Duplicate keys or invalid input return status 2. Use Python 3.12 with its standard library. Run python test.py for fixtures and python package.py rebuilt.zip for reproduction.

Example input

```json
{"rows": ["000", "001", "010", "011", "100", "101", "110", "111"], "labels": [0, 0, 0, 1, 1, 0, 1, 1], "gaps": [[2, 4, 3], [5, 1, 2]], "service": [1, 4, 0], "reads": 3, "recalls": 1, "slots": 2}
```

Expected output

```json
{"lifetime": 0}
```
