# OrbitTieDiagnosticRecallCeiling v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

The preceding stress run showed that faster recalls and better timing information help at different deadlines. This release certifies where there is no remaining speed or information improvement to buy, and where two small speed changes can replace telemetry. All statements use the unchanged reference set of 76 original timetable-informed orders.

Even with advance knowledge of the exact timetable and zero service time on every recall, only 12 of those 76 orders work with age-five expiry, and only 48 work at age six. Speeding diagnostic 4 alone already attains those ceilings without receiving any timing flags. These are upper bounds for the fixed forward timetable and inspection cap: a controller told the timetable can emulate any uninformed policy on one possible history, and reducing recall durations cannot invalidate a timely recall when observations and forward slots are unchanged. This excludes faster recall or additional reports alone as a way past the ceiling, not changes to expiry, forward slots, or the allowed number of inspections.

At age seven, the ceiling is 76. Without timing flags the original service profile retains 72. Each of diagnostics 3 and 5 sped up alone retains 74; speeding them together retains 76. This is the unique qualifying pair among the six possible pairs of two-tick diagnostic paths, and no single acceleration reaches 76. Diagnostic IDs are one-based labels, not order positions. The pair is an alternative to the previously verified reporting design at this expiry, not a universal substitute at earlier deadlines.

The independent literal oracle checks all 720 informed eligibility decisions and 1,292 per-order checks at the three oracle ceilings, three single-path comparisons and eleven age-seven blind subsets. It directly ages pending checks under each possible timetable. Run `python -m unittest -v` or `python diagnostic_recall_ceiling.py`. MIT. [Exact telemetry-and-speed predecessor](https://github.com/mitty93-lang/TheRiversEra/tree/0cedf50bc33d2dcd5e504aabac9e64f6c11a25cd/releases/RE-SPACE-ORBITTIEDIAGNOSTICRECALLTELEMETRY-001/v0.1.0).

[Download immutable ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/c26ab88c8c61dcf32ce270e7b48d00e333de4ca8/releases/RE-SPACE-ORBITTIEDIAGNOSTICRECALLCEILING-001/OrbitTieDiagnosticRecallCeiling-v0.1.0.zip).
