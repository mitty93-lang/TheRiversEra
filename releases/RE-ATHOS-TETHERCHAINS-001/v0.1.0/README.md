# TetherChains v0.1.0

TetherChains computes the lightest and heaviest allowed interleavings of ideal static segments. You enter separate ordered chains. The tool preserves the order inside each chain and returns exact masses, one ordering that attains each bound, and the shared terminal force.

For a segment with acceleration g and positive coefficient w, an entering force T adds mass Tw and leaves force T(1+gw). All multipliers must be positive. At a state k of chain prefix lengths, incoming force is T0 times the product of the multipliers in those prefixes. It depends on k, not the chosen interleaving. If chain i contributed the last segment, its incremental mass at k is T(k−e_i)w(i,k_i). Therefore the optimum at k is the minimum (or maximum) over predecessor optimum plus that common incremental mass. The empty state has zero mass. The recurrence is exact by induction, and the implementation follows predecessor states in product order. Equal mass chooses the lexicographically first witness. A fixed number of chains gives a polynomial state count in the chain lengths; this tool rejects grids larger than 50,000 states.

For the included example, the minimum is 23/160 and the maximum is 57/320. Greedily taking the lowest currently available acceleration produces 269/1600, which exceeds the minimum. All three schedules have the same terminal force, 21/32. The test independently checks 7,290 legal full orders across 243 cases, with exact signed rational inputs.

Run:
```sh
python -I -B tetherchains.py EXAMPLE.json
python -B -m unittest discover -v
```

JSON inputs are `initial_force` and `chains`; each segment is `[g,w]`. Supply integers or strings such as `"1/20"` in consistent units. Witness indexes use one-based [chain, segment] pairs. This is the ideal static mathematics of [TetherOrder](https://github.com/mitty93-lang/TheRiversEra/tree/b0d0b70c4f26487c58d41ba3453fbb59668fa035/projects/tetherorder) with fixed chain precedence, not a physical reordered orbital tether or a material qualification.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
