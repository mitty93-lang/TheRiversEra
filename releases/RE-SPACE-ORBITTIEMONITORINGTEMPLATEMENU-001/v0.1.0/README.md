# OrbitTieMonitoringTemplateMenu v0.1.0

How much adaptivity is needed to cut the cost of outage monitoring? OrbitTieNestedMonitoringGap compared one precommitted mask with a policy that freely reacts to the first outage. Here we allow an operator to preinstall at most K masks and choose one as soon as the first down slot is observed. From then on it follows that chosen mask. Billing is identical to the earlier work: a selected slot incurs its price only when a reading actually occurs in an outage.

The nested family has possible starts j from 0 to m−1, all ending immediately before slot m. Its two calendars for each start put the marker either at the start or at slot m, and every slot is a decision checkpoint. The healthy nominal calendar is included. The two histories for start j can first be told apart only by buying the marker in slot j. Thus the selected template must include that start. Assign each start to its selected template; a template never needs an armed slot not assigned to it. If the assigned set is S, its earliest starting outage stays down through every slot in S and pays exactly the sum of their prices; any later assigned start pays only a suffix. The worst cost is therefore the largest group sum. Conversely, arm the start slots in each group and choose the corresponding template at the observed start; that preserves all full-observation distinctions. This yields an exact reduction to minimizing the largest group sum over partitions into at most K groups. With positive prices and K no greater than m, exactly K groups may be used without increasing cost.

For prices 8, 7, 6, 5, the optimal worst costs with one through four templates are 26, 13, 11, 8. With eight unit-priced starts and only three templates, the optimum is three. The solver enumerates unlabeled groups using a fixed anchor; an independent literal verifier enumerates labeled assignments, calculates actual bills calendar by calendar, and replays every emitted policy on 54 generated instances. This is a finite synthetic construction, not an arbitrary-outage theorem or hardware claim.

```sh
python -I -B template_menu.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
