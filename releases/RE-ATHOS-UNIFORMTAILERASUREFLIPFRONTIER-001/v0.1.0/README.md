# UniformTailErasureFlipFrontier v0.1.0

How distinct do two binary status messages need to be when the receiver knows which positions were erased, but surviving bits can also arrive wrong? Ordinary and protected positions need not have the same error budgets. Prior work compared two specified erasure policies with flips limited to ordinary bits. This extension accepts arbitrary downward-closed joint budgets on the erasure and flip counts in up to three physical classes. It reports the exact maximal confusable and minimal separated distance vectors.

A budget vector sets one cap per class; a menu allows any vector bounded by at least one listed row. Marked erasures use the same missing positions in both explanations of a received word. A surviving received bit at a position where the codewords differ agrees with exactly one of them. The initial difference counts therefore have to be allocated among three disjoint groups: erased differences, differences flipped in the first explanation, and differences flipped in the second. Non-differing positions may be ignored because the budgets are downward closed. Conversely, any supported allocation yields a common received word: erase the first group and flip the designated surviving bits from each word. Therefore two words are confusable exactly when their class-wise difference vector is dominated by a sum of one erasure-budget row and two flip-budget rows. Capping those sums at the class widths and removing dominated sums preserves exactly the same downward-closed region.

For four ordinary and three protected bits, permit one marked erasure in each class. If a single surviving flip can affect only an ordinary bit, the minimal separating vectors, in ordinary/protected order, are (0,2) and (4,0). Let the single flip occur in either class instead. The separating frontier moves to (2,3), (3,2), and (4,0): two disagreements in protected bits alone no longer certify separation. One physical event limit does not determine the error frontier without stating where it can occur.

The independent oracle enumerates actual received words with explicit erasure masks and surviving flip subsets, then derives pairwise frontiers directly from intersections. Tests include 72 generated budget profiles, fixed comparison profiles, and input checks. Pairwise separation can check a proposed codebook; the tool does not claim to construct an optimal multi-message codebook or assess real equipment.

```sh
python -I -B erasure_flip_frontier.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
