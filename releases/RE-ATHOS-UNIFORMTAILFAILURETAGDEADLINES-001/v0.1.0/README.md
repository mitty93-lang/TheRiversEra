# UniformTailFailureTagDeadlines v0.1.0

Some missing-position reports need to finish sooner than others. [UniformTailTagPriceCeiling](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/ebb45ac43323ff3088a66775988335978e49b3f0/releases/RE-ATHOS-UNIFORMTAILTAGPRICECEILING-001/UniformTailTagPriceCeiling-v0.1.0.zip) used a shared price ceiling on consecutive shortlists supplied after inference. This release allows different ceilings for different missing positions, and bases leaf admissibility on reconstructed receipts rather than on contiguous labels.

## Worked example

Use the five words 0000, 1000, 0100, 0010, and 0001. A failure removes one of four positions, with weights 8,1,1,1, and the receiver observes the remaining characters without a position marker. Tag symbols 0 and 1 cost 1 and 3. Requiring no more than two possible original words per tag and receipt yields expected price 26/11 with all ceilings 9. Applying ceilings (6,3,4,8) raises the optimum to 36/11; one exact option uses tags 000, 1, 01, 001 with individual charges 3,3,4,5. Tighter ceilings (3,2,6,6) make the shortlist-two problem infeasible, but shortlist three then admits expected price 15/11. These examples show when an urgent low-weight event changes the best global design.

## Proof

Each possible erased position supplies an inverse map from receipt to compatible original words. At a partial tag with state set S and paid price p, every state in S must still satisfy its personal ceiling. A leaf is valid exactly when, for every receipt, the union of inverse words across states in S has size at most K. A valid leaf is no worse than splitting: every symbol price is positive and a split can only increase price. Otherwise try all nonempty ordered splits, add the appropriate edge charge to each child's paid price, and minimize total weight times final price. Every full binary prefix tree with these states either stops or has one of those splits. A unary branch can be contracted, reducing prices while keeping leaf candidate sets the same. Induction on the size of S establishes optimality; no feasible split means infeasible. The exact search is exponential in the number of states.

## Verify

The independent oracle enumerates 207 labeled trees per profile and filters each tag/receipt against the literal observed triples, not against the optimizer's cached inverse-map implementation. Two packaged tests cover 108 exact profiles, or 22,356 possible tree/profile combinations, plus edge cases. Run `python -B -m unittest -v test_label_deadlines.py`. Run `python package.py /path/to/new.zip` to rebuild.

The model assumes a correct auxiliary tag, one missing numbered position in a word of known length, and supplied prices and weights. It does not estimate physical latency.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Original MIT terms.
