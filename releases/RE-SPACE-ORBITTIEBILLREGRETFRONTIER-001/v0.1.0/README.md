# OrbitTieBillRegretFrontier v0.1.0

A planner may want to reduce the regret of an outage-monitoring plan without spending more than a particular worst-bill ceiling. OrbitTieJointPriceRegret supplied the two endpoints: the cheapest worst bill and the smallest worst regret. This release computes every nondominated middle option for the same circular legal-cut model. A single schedule is chosen across all joint price worlds.

Regret uses a separate perfect-information bill in each price world. For each possible band, precompute its maximum bill and maximum excess over a scenario-specific perfect-information floor. Global worst bill and regret are the corresponding maxima over bands. For each attainable peak threshold, discard band edges above the threshold and solve the exact bottleneck regret path on each legal opening of the circle. A strict regret drop compared with all smaller caps certifies a nondominated point. Every schedule's peak is a band maximum, so checking those thresholds loses no feasible Pareto point.

The worked support gives three exact (bill, regret) pairs: (25,8), (27,7), and (28,3). If the bill cannot exceed 27, the middle point is the best feasible regret and would be missed by reporting endpoints alone. This is a stipulated finite nested-outage model, not observed tariffs or expected savings.

The independent oracle exhausts permitted common cut sets, bills every physical outage start directly, and checks each returned witness and the complete frontier over 63 synthetic menus.

```sh
python -I -B regret_frontier.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
