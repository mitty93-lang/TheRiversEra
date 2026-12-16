# OrbitLawSet v0.1.0

How much can orbital battery sizing change if one of several complete switching laws governs the entire finite mission, rather than allowing their constituent probabilities to be combined? OrbitLawSet computes exact first-shortfall risks for a finite portfolio of stationary laws and compares them to the independently varying interval relaxation used by OrbitRiskBounds.

In the included two-step, zero-capacity example, either fixed law is individually safe: exact risk interval **[0, 0]**. Forming the row-wise rectangular hull permits the first transition from one law and the second from the other, producing **[0, 1]**. At risk limit 1/4, the tested minimum capacity therefore changes from **0 J to 1 J**. This is a reproducible illustrative counterexample, not a flight estimate or a claim that a storage-less spacecraft is feasible.

## Model and assumptions

A complete law gives an outcome-probability vector for each profile state. It is selected once, stays fixed throughout the horizon, and is not treated as a random mixture by the tool. Each outcome fixes a destination and signed net draw in integer joules. The store starts full; surplus clips at capacity. First attempted overdraw is absorbing. No probabilities, horizon, loads or reserve values are inferred from data, and no intra-transition constraints, later failures, or unserved energy magnitude are modeled.

For each fixed law, propagate live mass across pairs of profile and stored energy using exact rationals. Lost live mass is exactly the first-shortfall probability. Take extrema across the finite named list and return all attaining names. The index-aligned coordinate minimum/maximum over laws yields the row interval relaxation. Every fixed law belongs to that uncertainty family, so its extrema are outer-bounded by the rectangular results. Those relaxed rows may vary independently at each step and observed full state; different rows from different laws can thereby create trajectories unavailable to any fixed law.

This is **not** exact optimization over a continuous family of fixed laws or over its convex hull. For example, a two-transition first-failure probability can be p(1−p) if the same parameter p governs both rows. Its values at p=0 and p=1 are zero, while the fixed midpoint gives 1/4; the unit test checks all three named laws. The finite optimizer never claims that interval endpoints suffice.

Background primary research: Wolfram Wiesemann, Daniel Kuhn and Berç Rustem, *Robust Markov Decision Processes*, Mathematics of Operations Research 38(1), 153–183 (2013), https://doi.org/10.1287/moor.1120.0566. The article provides context on structured and rectangular transition uncertainty, not the program’s mission data or numeric claims. OrbitRiskBounds is included unchanged as the comparator; finite named-law handling, witnesses, and independent evidence are original.

## Reproduce

Python 3.10+, standard library only. Run `python -I orbitlawset.py EXAMPLE.json`, then `python -B -m unittest -v`. Each outcome row is `[source,destination,net_draw_j]`; each law supplies one exact rational probability per outcome. For each originating state, each law must sum to one, including states that the start cannot reach. Capacity is tested over the integers zero through the requested maximum (up to 24 J); null means no tested capacity meets the stated bound. Up to 12 states, 64 outcomes, 12 named laws and 16 steps are supported. Tests compare to exhaustive chronological weighted full paths on 1,215 small cases and exercise the conservative and inverted witnesses, the midpoint counterexample, exact decimal handling and the isolated CLI.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
