# UniformTailPrefixTagCost v0.1.0

A controller that knows the failed separator might not need to send its full identity. BoundaryTagBudget limited the number of side tags. This release instead asks for the smallest expected length of a binary prefix tag while placing a hard limit on the worst plausible-status shortlist. The status codebook is fixed, and declared positive integer weights specify a relative frequency model for the intact layout and each single-boundary failure.

For each group of states, combine plausible messages by receipt. The group is admissible only when every such union meets the shortlist cap. For any partition into admissible groups, one binary tag labels each group. Huffman coding gives its minimum weighted length. Enumerating all admissible partitions and comparing exact rational weighted lengths therefore solves the joint grouping/coding problem. A single group can use the empty tag. A partition is rejected even if its expected list would be small when any one receipt exceeds the hard cap.

For the worked four-bit book and state weights (8,1,1,1), enforcing worst shortlist three costs one expected tag bit, versus 16/11 bits when every state is named by an optimal prefix code. It avoids changing the underlying status codebook. The tag uses a reliable sender that knows the boundary state; the model does not charge framing or error protection of that side channel. The stated weights are synthetic, not measured rates.

The independent oracle enumerates literal inverse receipt memberships, labeled tag assignments, and every binary tree bipartition rather than using Huffman merges. It verifies optimum expected lengths or infeasibility on 48 bounded profiles. The underlying MIT block receipt implementation is included unchanged.

```sh
python -I -B prefix_tags.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
