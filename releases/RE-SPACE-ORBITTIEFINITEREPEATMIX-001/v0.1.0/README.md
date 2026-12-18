# OrbitTieFiniteRepeatMix v0.1.0

[OrbitTieTwoWorldMix](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/bc756079d19ea8794c5c3774b38864904f48caef/releases/RE-SPACE-ORBITTIETWOWORLDMIX-001/OrbitTieTwoWorldMix-v0.1.0.zip) finds the best fractional assignment of two-world monitoring schedules. An operator with a fixed number of trials cannot always realize that fraction. This release finds the best deterministic schedule list for exactly R comparable runs. It distinguishes a whole-run assignment plan from an expectation over a random draw.

## Worked example

For joint prices (1,1,3,5) and (1,3,5,1), allow every phase as a cut and at most two circular bands. For one run the smallest worst profile-average peak bill is 7. Two runs lower the optimum to 13/2; schedules with cuts (1,3) and (2,3) total 13 in each profile. Three runs lower it to 19/3, attaining the fractional lower bound: use (0,3) once and (2,3) twice, totaling 19 in each profile. The second step is a real integrality gap: 13/2 minus 19/3 is 1/6. No fractional assignment was assumed for the two-run optimum.

## Proof and limits

Enumerate each feasible cut set's two peak bills. Starting with the total vector (0,0), at each of R rounds add the bill vector of one schedule. Keep a witness for a total vector; if another vector is no greater in both coordinates, drop the worse vector because adding any common suffix preserves both inequalities. Induction covers every nondominated reachable result. Minimize the larger final sum divided by R. This is exact finite-state enumeration, not a polynomial-time claim in the bit lengths of prices. The fractional mixture permits any proportions, so it is a lower bound.

The entire sequence is chosen before knowing which complete profile governs all R runs. The budget controls the average of individual peak bills for that profile. It does not control the largest individual bill or allow prices to switch between runs. The prices are synthetic.

## Reproduce

Run `python -B -m unittest -v test_repeat_mix.py`. The independent oracle assigns each phase to a literal circular band and enumerates whole sequence products, without dominance pruning or the hull. It checks 90 price/menu/horizon cases, 24,220 candidate sequences, and the returned witness. `world_mix.py` is unchanged source from the MIT predecessor, inspected at its immutable ZIP. Run `python package.py /path/to/new.zip` to rebuild.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT and original notices.
