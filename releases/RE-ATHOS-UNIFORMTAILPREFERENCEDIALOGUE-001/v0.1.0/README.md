# UniformTailPreferenceDialogue v0.1.0

A single preference question can distinguish two choices, but three reserve plans may need a follow-up. This finite model asks what one or two adaptive threshold questions buy when answers can overlap near a threshold. It optimizes among a specified menu of permitted questions, not all continuous thresholds.

The fixture has two funding profiles with modeled weights 7/10 and 3/10. The steady, middle and spiky plans have losses (8,8), (3,9), and (0,10), respectively. Their worst-half / worst-fifth weighted scores are, for rare-tail weight q, respectively 8, 33/5 + 12q/5, and 6 + 4q. As q rises, the best plan switches from spiky to middle at 3/8 and from middle to steady at 7/12. We permit asking at 3/8, 1/2, or 7/12. If the overlap radius is e, a lower answer permits q at most cutoff+e and an upper answer permits q at least cutoff-e, both clipped to the currently possible interval.

| Answer overlap radius | No question | At most one | At most two |
| ---: | ---: | ---: | ---: |
| 0 | 1 | 1/5 | 0 |
| 1/40 | 1 | 13/50 | 3/50 |
| 1/10 | 1 | 11/25 | 6/25 |

Each value is an exact worst preference regret relative to the known-preference robust winner. A two-question policy first asks at 3/8. On the lower answer choose spiky; only on the upper answer ask at 7/12, then choose middle or steady according to the response. When answers overlap, the same tree has nonzero worst regret, quantified above. This model describes allowable answers under an explicit mathematical assumption, not observed response behavior.

The solver constructs exact risk envelopes from compatible tail-threshold cells, then uses a dynamic program over the remaining preference interval and question budget. At a stop, maximize each plan's regret across the interval; all extrema are interval endpoints or affine intersections. For a question take the worse of the feasible answer branches, intersecting them with the prior interval; minimize over admissible threshold queries and stopping. The independent oracle uses literal sorted outcomes under the fixed test law and directly enumerates every complete labeled tree up to depth two: 2,703 per menu/radius configuration, with six exact configurations, plus the analytic clean-answer result. Uses the WeightSwitch code unchanged and generalizes the ambiguity model of [AmbiguousPreference](https://github.com/mitty93-lang/TheRiversEra/tree/654c3d7b39389721399ecf72ba497655f510b0b9/releases/RE-ATHOS-UNIFORMTAILAMBIGUOUSPREFERENCE-001/v0.1.0).

Run `python -B tail_preference_dialogue.py` and `python -B -m unittest -v test_tail_preference_dialogue.py`. Synthetic finite benchmark, not a deployed system. MIT. Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
