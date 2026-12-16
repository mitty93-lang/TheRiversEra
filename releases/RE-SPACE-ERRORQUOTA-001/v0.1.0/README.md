# ErrorQuota v0.1.0

An exact finite study of optional-work guarantees from civilian orbital reserve reports subject to a bounded number of binary transcription errors. Each declared true profile has a report word. A received word can be any word at Hamming distance at most the given error radius from the true word. The model has no stochastic error-rate or threat assumption. Receiving any report consumes a declared per-profile reserve burden, independently of which word arrives. The menu must meet every hard reserve checkpoint after that debit for every compatible profile.

For a fixed received word, a decision may depend on the word but not the true profile. Its greatest feasible reward is therefore the greatest among menus whose reserve is adequate for every profile in that word's Hamming ball. Report branches do not share decisions, so the worst branch of their independent optima is the sharp guarantee, attained by selecting each branch optimum. A branch with no feasible menu makes the report policy infeasible (null), distinct from a feasible zero. A no-report comparator pays no report burden.

For two equal-length binary words separated by d differing coordinates, radius-t balls are disjoint exactly when d > 2t: the triangle inequality proves one implication; a received word splitting the differing coordinates as evenly as possible proves the converse. See R. W. Hamming, [Error Detecting and Error Correcting Codes](https://doi.org/10.1002/j.1538-7305.1950.tb00463.x), 1950. That disjointness can enable distinct menus, but it cannot compensate for inadequate reserve and is not necessary when overlapping profiles share a feasible high-reward menu.

In the synthetic witness a clean two-bit report guarantees eight points. One allowed error cuts that to zero. A three-bit repetition restores eight if the reserve burden is three units; a four-unit debit again cuts it to zero, despite ample later reserve. The independent acceptance oracle enumerates every allowed bit-flip subset and every complete received-word decision policy over 288 representative finite cases. Five extracted tests cover monotonicity, no fallback and isolated golden output. This is a declared mathematical report and burden model, not sensor, communications, or flight validation. No empirical probabilities are inferred.

Run `python -B -I errorquota.py EXAMPLE.json` and `python -B -m unittest -v` after extraction. Standard library only.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Original MIT release.
