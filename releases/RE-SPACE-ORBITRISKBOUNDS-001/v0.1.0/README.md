# OrbitRiskBounds v0.1.0

An exact interval of first-shortfall risk for an initially full, lossless electrical store over a finite sequence of modeled orbital profile switches. Instead of using one exact switching law as in OrbitSwitchRisk, the operator supplies a lower and upper probability for each allowed transition. The output includes the smallest tested integer capacity whose worst admissible risk does not exceed the requested limit.

In the included two-step example, the bounds are 7/16 to 15/16 at 0 J, 1/16 to 9/16 at 1 J, and exactly zero at 2 J. A worst-case tolerance of 1/2 requires 2 J. A request of 9/16 admits 1 J exactly; these are stated synthetic probabilities, not observations or measured flight risk.

## Model and exactness

Each transition consumes a signed integer net draw (negative is a surplus). Surplus is clipped at capacity. An attempted draw exceeding stored charge is absorbing first failure. No deficit within an edge or later unmet energy is estimated. Parallel outcomes are allowed; their probabilities lie in the row's box intervals and must sum to one. Rows are independently selectable at each time, observed profile and stored energy. Consequently the endpoints are attained over this rectangular family; if the same unknown row must be fixed throughout the mission, these are valid outer bounds, not generally tight.

For zero remaining steps, each live configuration has zero failure probability. At the next layer, give a failing outcome value one and every surviving outcome the preceding layer's value at its destination and updated charge. For the upper bound, fill each edge to its lower probability then allocate remaining mass to largest continuation values first, up to each upper bound. For the lower bound, reverse that order. If any mass could be moved from a worse coefficient to a better unsaturated one, the weighted result improves, proving the greedy extremum. Induction and independent choice of rows at different decision points make each endpoint attainable by a time- and state-dependent row policy. With point probability intervals this reduces to the exact fixed-law probability; the package checks the two-profile OrbitSwitchRisk golden case of 1/2. The storage result is bounded by completed transitions, as in OrbitFiniteEnvelope; this program does not extend that duration envelope or establish hardware adequacy.

Primary mathematical background: Robert Givan, Sonia Leach, and Thomas Dean, *Bounded-parameter Markov decision processes*, Artificial Intelligence 122 (2000), 71–109. DOI https://doi.org/10.1016/S0004-3702(00)00047-3. Authors' technical report: https://cs.brown.edu/research/pubs/techreports/reports/CS-97-05.html. The application, fixture and implementation here are original; the published article provides interval transition background, not the example probabilities.

## Run and verification

Python 3.10+, standard library only. Run `python orbitriskbounds.py EXAMPLE.json` and `python -m unittest -v`. Transition rows are `[from,to,lower_probability,upper_probability,net_draw_j]`; the capacity search covers integers zero through the supplied maximum (at most 24 J), and null means no tested capacity meets the tolerance. Bounds support up to 12 profiles, 64 transitions, and 16 steps. Four extracted tests cover exact result bytes, infeasible probabilities, point-model collapse, threshold equality, and a separate exhaustive forward-path oracle over 6,996 permissible complete quarter-grid policies across 144 cases. The independent oracle's grid contains all row vertices for its tested interval endpoints, so exhaustive policies check the exact continuous-box extrema on those cases.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
