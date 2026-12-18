# UniformTailPreferencePortfolio v0.1.0

A team can clarify preferences before choosing a reserve plan, but it may need to prepare the candidate plans before asking anything. A two-question budget does not help the team choose a plan that was never made ready. This exact benchmark separates the work budget for questions from the number of plans that can be ready at once.

Take the three-plan [PreferenceCredit example](https://github.com/mitty93-lang/TheRiversEra/tree/2cf732c5202814fb62445863481a04efbb862a70/releases/RE-ATHOS-UNIFORMTAILPREFERENCECREDIT-001/v0.1.0). The allowed questions are at rare-tail weights 3/8, 1/2, and 7/12. At most two can be asked. The 3/8 question costs three work credits after its lower answer and one after its higher answer; either answer to the other questions costs two. Before any reply is known, select a set of plans to prepare. A terminal branch must choose from that set, but the regret benchmark remains the best plan from the full original menu at the actual preference. We do not make the benchmark weaker just because the operator prepared fewer plans.

| Prepared-plan capacity | 1 | 2 | 3 |
| ---: | ---: | ---: | ---: |
| Clean answers, three question credits | 1 | 1/5 | 0 |
| Overlapping answers (radius 1/40), three question credits | 1 | 13/50 | 3/50 |

When only one plan can be prepared, middle minimizes regret. With two, prepare spiky and steady; the middle preference range cannot select middle even when a question narrows the range. With three and clean answers, first ask at 3/8 and choose spiky on a lower answer. Only the upper branch asks at 7/12 and selects middle or steady. The two sequential questions cost at most three credits on each realized path. This example shows that question capacity and plan readiness can be simultaneously binding.

The exact routine enumerates prepared subsets and solves the robust interval dynamic program for each fixed set. At a terminal action it compares against all plans, and each possible answer uses its own remaining budget. The independent literal oracle enumerates every labeled depth-two tree, evaluates reachable leaves under each answer region, and counts how many distinct plans these leaves use. A tree is feasible if those plans fit the preparation cap: the entire set can be prepared in advance. This direct enumeration verifies the production subset optimization over eight configurations, three readiness capacities and four budgets. Synthetic finite model, not a real operations or behavior estimate. MIT. Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

Run `python -B tail_preference_portfolio.py` and `python -B -m unittest -v test_tail_preference_portfolio.py`. The original WeightSwitch module is unchanged.
