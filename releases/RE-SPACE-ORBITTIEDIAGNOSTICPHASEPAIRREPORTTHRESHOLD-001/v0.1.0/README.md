# Exact readiness-report threshold

Suppose at most f readiness answers are wrong and at most e are visibly missing. The shortest fixed report that recovers the full-information worst-case menu in the three established phase pairs is exactly 2f+e+1 answers about individually named cuts. At phase pair 3+4 this menu contains at least 60 viable orders. This generalizes the earlier three-answer bound for one error and four-answer bound for one error plus one omission.

The two single-ready configurations differ on each named answer but agree on “both ready?” answers. If their truthful strings differ at no more than 2f+e positions, erase up to e differences and split the others between the two error budgets. The same delivered report is then possible from both worlds, forcing the smaller intersection of their order sets. Conversely, repeat either named question 2f+e+1 times; even after e omissions, the truthful side has a strict majority. The answer partitions the configurations, and each partition's viable-order menu meets the full-information floor in this finite example. This does not require a common diagnostic policy before execution learns the actual configuration.

Tests include 532 literal order-calendar cases and 324 explicit noisy-string intersections. Run python -m unittest -v. Adam Joseph Rivers, CEO and Founder, Synthicsoft Labs LLC. MIT source.
