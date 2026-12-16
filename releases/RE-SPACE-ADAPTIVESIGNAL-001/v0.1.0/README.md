# AdaptiveSignal v0.1.0

Exact worst-case scheduling of a civilian optional-work menu under two sequential, deterministic clarification opportunities. The first result can determine which second test to buy. Every path must stay within the same budget, and every possible profile on that path must respect each declared hard reserve checkpoint. Rewards are exact nonnegative integers; signed reserve traces are supplied for each menu/profile, after mandatory service and any modeled optional work. A positive final reserve never repairs an earlier deficit. No reward can compensate for a negative checkpoint.

This extends SignalBudget's fixed portfolios to contingent evidence acquisition. Tests cost positive units of a separate declared evidence budget; they are not added to the reserve traces. Test labels are stipulated and available before any irrevocable menu choice. The calculation assumes fixed state and no new uncertainty during the two observations. It does not validate sensors, generate physical energy traces, assign probabilities, or recommend flight operations.

## Exact witness

In the four-profile synthetic case, two tests are affordable. The first test identifies group A or B, then the second test resolves the profile within that group. Fixed pairs cannot distinguish all profiles under the same budget: group/left conflates B, group/right conflates A, and left/right conflates one A and one B. Exactly nine points are guaranteed by the adaptive policy; the best fixed pair and no signal both guarantee zero. Tests may stop early. An infeasible guarantee is reported as null, distinct from zero.

The tests compare the solver against independently enumerated whole policies over all 256 binary left/right label maps and three budgets (768 games), and check a missing fallback, invalid costs and an unrepaired prefix deficit. The backward calculation is exact because each observable branch admits a separate second test and final menu, subject to its own remaining budget; for a fixed first test the minimum branch optimum is both achievable and an upper bound. The fixed comparison entirely enumerates subsets of size at most two.

## Civilian context and limits

NASA Glenn's [Nickel-Hydrogen Battery Cell Life Test Program Update](https://ntrs.nasa.gov/citations/20050192330) describes a historical approximate 55-minute sunlight and 35-minute eclipse cycle and storage supporting the eclipse portion. Those two durations motivate illustrating two hard checkpoints; the labels, reserves, reward and budget here are synthetic and are not derived from ISS telemetry or hardware.

## Reproduce

Run `python -B -I adaptivesignal.py EXAMPLE.json` and `python -B -m unittest -v` on the extracted source. Standard library only.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Original release under MIT.
