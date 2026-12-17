# UniformTailSourceLayout v0.1.0

**A whole precision budget can be wasted if one independently surviving source carries no information.** In the worked calibrated-mixture design, three sources serve five readings. One source's entire batch may be wrong, and its identity is unmarked. Leave the parameter-insensitive reading alone on a source, and even upgrading all five readings leaves width 5/48. Repartition the same readings across three sources and the target width 5/128 is feasible at total price 7. Keeping the baseline reassignment needs 9. A different layout reaches the tighter width 5/192 at price 14. No additional probes or sources are needed for these comparisons.

## Reproduction and scope

The four unit-uniform supports, calibrated one-dimensional mixture, known nested floor grids and target expected excess follow the existing statistical line. A layout partitions slots into declared sources and has a fixed activation price. Independently, each probe can purchase fine precision at its declared price. One unknown wrong source may arbitrarily alter the codes in its batch. This is a controlled common-source calibration error model, not a field or hardware test.

```sh
python -I -B source_layout.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

For disjoint sources, one erroneous source per law means two laws are compatible exactly when no more than two source code vectors differ. With three sources, agreement on even one whole batch suffices. If a singleton batch is constant across the calibrated family, all laws agree there, so even perfect knowledge of that batch and refined readings elsewhere cannot eliminate maximum ambiguity from the declared model. The worked singleton's threshold 4/3 has exactly zero slope along the normalized mean and second-moment preserving perturbation. Thus equal group count does not ensure equal worst-case precision. For each fixed layout the exact nested-grid solver enumerates all upgrade sets, and adding a constant activation cost to every such point preserves dominance. A separate direct receiver oracle enumerates paired possible fault groups and common-bin inequalities without using that frontier decomposition. It checks 1,536 complete layout/precision choices across 12 matched fields.

UniformTailGroupResolution fixes the source groups and then allocates precision. This extension optimizes source assignment and upgrades jointly over the declared menu; it does not claim completeness beyond that menu.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
