# RecycleRisk

RecycleCut computes water-reserve failure for given independent daily outage probabilities. This counterpart asks what is certified when missed recycler days can be dependent, their total mean is known, and outage placement is exchangeable within a bounded horizon. Early and late outages remain physically distinct in the model: exchangeability only sets equal probability for subsets of equal cardinality. The tool reports exact risk endpoints and attaining mixtures of outage counts.

For each count k, evaluate all subsets by unchanged HabitatWater and compute fraction f(k) that fail. Under exchangeability conditional on k the subset is uniform, so risk is E[f(K)]. The feasible finite distribution has total mass one and stated E[K]. Any extreme point has at most two atoms (otherwise perturb three weights preserving those two equations), and enumerating those two-atom supports gives sharp endpoints. No claim is made about calendar-specific marginals, physical reliance, or potable safety. A mean alone without exchangeability need not satisfy these reported bounds.

Run `python -I -B recyclerisk.py EXAMPLE.json`. The horizon is at most ten days. An impossible mean exits 2. Independent tests evaluate stock paths directly and enumerate count probabilities on a separate finite grid, checking each reported witness.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
