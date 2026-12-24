# ATHOS UrnPosterior Workbook v0.2.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

In a classroom experiment that draws without replacement from one of several
possible urn inventories, record earlier observed group-count intervals, and
then which of two groups appears first and at what draw. This worksheet
updates the source urn probabilities and the joint remaining inventory
distribution. It predicts each category on the next draw, including the
possibility that the urn is exhausted. Use it to distinguish a change in
the likely source from a change in the likely next observation.

    python -B observed_inventory.py arrival-observed-example.json
    python -B -m unittest -v test_observed_inventory test_conditional_arrival

Same input as the exact conditional waiting parent. The combined observed
event's probability is under the original prior, including initial group
evidence. Remaining counts refer to the observed first group, the other
target group, and everything else combined. Exact posterior weights are
relative to the observed event. Impossible observations hold; malformed or
oversized inputs fail. The solver checks normalization and compares the
next-other probability with the existing one-step waiting law.

Example source posterior A=5/9, B=4/9, next draw first target 5/27,
other target 11/27, neither 11/27. Independent labeled permutation
enumeration matched 96 cases, parent waiting-law tests cover 200 additional
cases, all four tests passed. The finite counts law is an educational
abstract probability exercise, no wagering or physical application.

Original license preserved; new first-party source uses the included attribution license.

## Block predictive extension
See [BLOCK-PREDICTIVE.md](BLOCK-PREDICTIVE.md) for the block-count law and conditional source update.

## Observed block extension
See [OBSERVED-BLOCK.md](OBSERVED-BLOCK.md) for interval-conditioned inventory and next-draw prediction.

## Sequential block filtering
See [SEQUENTIAL-BLOCKS.md](SEQUENTIAL-BLOCKS.md) for multiple partial observations.

## Future block-pair prediction

See [Future pair](FUTURE-PAIR.md) for exact predictive joint counts, exhaustion, covariance and source conditional after sequential observations.

[Future ordinal arrival](ORDINAL.md) computes the exact target-arrival
time law after sequential interval observations, including insufficient
remaining inventory and finite-horizon pending mass.

[Joint two-ordinal target arrivals](ORDINAL-PAIR.md) computes the
complete finite horizon pair law, source posteriors and gap statistics
after sequential observations.


## Complete finite-probability workbook

This integrated product preserves the exact original UrnPosterior and
incorporates ten native educational probability operations: origin
posterior, first/both-group arrival, conditional first arrival,
observed inventory, block prediction, observed block, sequential blocks,
future block pairs, ordinal arrival and joint ordinal arrival.
Each query supplies an ID, operation and explicit input worksheet.

    python -B urn_workbook.py workbook-example.json
    python -B urn_workbook.py workbook-example.json --verify WORKBOOK-RESULT.json
    python -B -m unittest discover -v
    python -B package.py ../ATHOS-UrnPosterior-Workbook-v0.2.0.zip

The workbook records exact rational outputs and the input digest, and
reports impossible events as held queries with exit status 1. Malformed
inputs fail with exit 2 and no partial report. Exact verification of a
previously saved report succeeds with a separate verified flag while
retaining the number of held queries. No network and no third-party
dependencies. Original source example and all earlier native tests retained.
All calculations concern abstract finite classroom urns, not wagering,
targeting or physical applications.

An additive version of [the original UrnPosterior v0.1.0](https://github.com/mitty93-lang/TheRiversEra/blob/e3877aa2461b9b2f2307d855044aa4b2751f435c/releases/RE-ATHOS-RESEARCH-001/v0.1.0/urnposterior.zip).
Original public SHA-256 41fe6176ecff65242a95b2afc1454fa2613289382517ea1d2be3471bf51e7e45.
Original MIT grants and notice preserved. New first-party v0.2.0 source:
LicenseRef-NULLIFY-Attribution-1.0 (exact complete text supplied).
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
https://github.com/mitty93-lang/NULLIFY.

All 28 original and integrated regression tests passed, with exact independent labeled enumeration covering 270 joint, 144 observed-block, 160 predictive, 200 conditional, 128 future-pair, 96 observed inventory, 120 ordinal, 120 joint ordinal and 162 sequential-block cases.
