# UniformTailTagPriceCeiling v0.1.0

A diagnostic tag can be inexpensive on average yet occasionally exceed the receiver's delivery budget. This follow-up to [UniformTailAsymmetricTagCost](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/0bb876ddca6603da568f28bd7d79dbb99cd43774/releases/RE-ATHOS-UNIFORMTAILASYMMETRICTAGCOST-001/UniformTailAsymmetricTagCost-v0.1.0.zip) gives an ordered shortlist tagger a separate hard cap on the price of every emitted tag. It answers two questions: whether any ordered encoder fits that cap, and what smallest expected tag price the feasible encoders attain.

## Worked example

Five possible labels in order have weights 8, 8, 1, 1, 1. A terminal shortlist may contain two labels; the prices to send 0 and 1 are 1 and 3. At a maximum price of 4, tags 00, 01, and 1 for consecutive shortlists yield an expected price of 42/19. Raising the cap to 5 does not improve it. At cap 6, tags 0, 10, and 11 reduce it to 30/19. No encoder fits a cap of 3. The result quantifies the tradeoff between average cost and the slowest affordable tag.

## Method and proof

A state is an interval of ordered labels and remaining price budget. Stop if the interval is short enough. Otherwise split at every interior boundary and subtract the actual edge price from each child's remaining budget. A split contributes each edge price times its subtree weight plus the two weighted subtree optima. Every feasible ordered binary tree either stops or has one such split; conversely each feasible recurrence choice constructs a tree. Inducting by interval length proves optimality. No full binary tree on at most n nonempty leaves needs a path longer than n minus one edges. Scanning integer caps through (n minus one) times the larger edge price therefore suffices to find all strict expected-cost improvements. With fixed cap B, there are O(n² B) states and O(n³ B) candidate splits; reconstructing/comparing witness tuples adds output-dependent work.

The caller supplies ordered status labels and weights after upstream inference. This release isolates the exact tag-pricing stage; it does not model a new physical communication channel or estimate label frequencies.

## Reproduce

Run `python -B -m unittest -v test_tag_ceiling.py` from this directory. The separate oracle enumerates literal ordered partitions and every ordered full binary tree for each partition. It checks 104 profiles, 1,224 partition/tree pairs, and 684 budgeted optimums. Run `python package.py /path/to/new.zip` to recreate the archive.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT; see LICENSE and NOTICE.
