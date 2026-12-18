# OrbitTieTwoWorldMix v0.1.0

A single outage-monitoring schedule can be the best option for one deployment and still be too expensive to use every time. This follow-up to [OrbitTieBillRegretFrontier](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/2dd2c27abd88dd0e383d523ba3fe7c938497de2f/releases/RE-SPACE-ORBITTIEBILLREGRETFRONTIER-001/OrbitTieBillRegretFrontier-v0.1.0.zip) asks a separate question: if assignments can vary across comparable repetitions, what fraction should use each schedule to minimize the worse of two expected peak bills?

## Worked example

Two price profiles are (1,1,3,5) and (1,5,3,3). All four starts are legal cuts, and each schedule uses at most two circular bands. The best single schedule has worst peak bill 8. Cuts (0,3) give the two-world bill vector (5,9); cuts (0,2) give (8,6). Assigning the first schedule to one-third of repetitions and the second to two-thirds gives expected peak bill 7 in both worlds, an improvement of 1. A realized peak bill may still be 9. This is an expectation result, not a lower per-occurrence bound.

## Exact construction

For each cut set, sum the prices within each band and take the peak band bill separately in each profile. Enumerate all legal cut sets, then construct the lower convex hull of these bill vectors, keeping rational arithmetic. Expected bill vectors of world-blind mixes form their convex hull. The two-coordinate maximum is monotone, so an optimum lies on its lower nondominated boundary. Along each hull edge the maximum of its two affine coordinates is minimized at an endpoint or where the coordinates cross. This gives an exact optimum supported on at most two schedules.

The environment may fix either complete price profile without seeing the individual schedule assignment. If price selection responds to the realized draw, or the operator must respect a hard cap on every individual bill, this guarantee does not apply. The profiles are synthetic and the implementation enumerates cut sets rather than claiming a polynomial-time optimizer in input length.

## Reproduce

Run `python -B -m unittest -v test_world_mix.py`. An independent subset mask allocates every phase to a literal circular band, then checks every pairwise crossing without using the lower hull. Across 279 menus and 4,158 cut selections it agrees with the optimizer and verifies the returned mix. Run `python package.py /path/to/new.zip` to rebuild.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT with original notices.
