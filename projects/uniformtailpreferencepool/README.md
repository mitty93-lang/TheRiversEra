# UniformTailPreferencePool v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

A planner can spend one pool on setting up possible reserve plans and on asking questions to choose among them. Preparing a plan uses money or work before any answer is known. Asking a branch-specific question uses it only if that branch is reached. The units in this synthetic example are comparable planning units, not market prices.

With preparation prices 2, 5 and 1 for steady, middle and spiky, a total budget of 4 cannot beat clean worst-case regret 2. At 5, spending 3 to ready spiky and steady and reserving 2 for one question reduces that to 1/5. The guarantee stays at 1/5 through budget 10. At 11, setup 8 and worst-path questioning 3 permit zero regret. For threshold overlap 1/40, those same breakpoints give 2, 13/50 and 3/50. Charging three rather than one on the cheap branch of the first question moves the clean zero-regret minimum from 11 to 13.

Each feasible policy has a split: its fixed preparation quote plus the greatest actual charge along any reachable question path fits the pooled budget. Conversely, each feasible split from the fixed-preparation/fixed-question solver fits the pooled budget. Therefore the best split is exact. The oracle separately enumerates all 2,703 possible depth-two labeled trees per configuration, recomputes literal tail-score lines, and combines the price of the union of reachable plans with the most expensive reachable question path. It checks 156 budgets over 12 fee and ambiguity configurations. Regret is always compared against the complete original menu.

Run `python -m unittest -v` or `python tail_preference_pool.py`. MIT. [Exact separate-budget predecessor](https://github.com/mitty93-lang/TheRiversEra/tree/ad145ca5b88108bc56c1e6cccb07c916879d735d/releases/RE-ATHOS-UNIFORMTAILPREFERENCETARIFFS-001/v0.1.0).

[Download immutable ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/78cd66bb91b263086df6b9c40b5fbcbd2bb61582/releases/RE-ATHOS-UNIFORMTAILPREFERENCEPOOL-001/UniformTailPreferencePool-v0.1.0.zip).
