# UniformTailAvailabilityLabels v0.1.0

**Four availability labels buy the same precision guarantee as full source identity; three cannot.** There are four sources, so the true availability has five possibilities: no source missing, or one of the four missing. For the worked expected-excess width target of 5/128, one, two, or three distinct status labels all require budget 11. Four labels lower the exact budget to 9, the same as using all five status labels. Choosing which statuses share a label is part of the optimization, not a prescribed coarse encoding.

The known nested floor quantizers and exact moment-stable mixture follow the earlier studies. Upfront precision and each labelled branch's later upgrades have declared nonrefundable prices. A chosen late upgrade slot is charged even if its source can be missing under that coarse label. The true erasure pattern is visible to the estimator on delivery, but only the status label is available to the late purchasing policy. No reported values or erroneous-source identities are used for procurement. At most one surviving source's batch may contain arbitrary wrong codes. The price is a worst-case deterministic guarantee.

```sh
python -I -B availability_labels.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

For an upfront mask and a spend cap, each affordable late mask covers exactly the true availability states in which it guarantees the width target. A policy using at most k labels exists precisely when at most k such sets cover all states. Every feasible policy supplies a cover; every cover supplies a policy by assigning each state to a selected covering mask, even when covers overlap. Thus the exact end-to-end price follows by searching every upfront mask and using finite set-cover dynamic programming. The cell-width calculation respects half-open quantizer bins and uses suprema. An independent oracle enumerates explicit set partitions of the status states and solves direct common-bin constraints; 12 geometry/price menus, 48 target settings and 240 labelled budget values match. No sensor or hardware claims.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
