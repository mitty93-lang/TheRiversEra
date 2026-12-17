# UniformTailDeletionBoundaryBudget v0.1.0

Where a loss notice is placed can affect how many original messages remain plausible. This release chooses the best *layout* of labeled blocks, rather than evaluating a block layout supplied in advance as UniformTailBlockDeletionLists did. Every possible contiguous cut set is searched, and the binary codebook is reoptimized separately for each. The comparison is between designs with equal sent length, status count, loss budget and flip budget.

A boundary separates two adjacent labeled blocks in the receipt. If a block gets shorter, the receiver knows where in the word to look, but does not learn the exact lost coordinate inside that block. The number of boundaries is a design count, not an asserted wire-bit cost. Adding a boundary refines the observation and cannot increase the minimum worst list: coalesce the two labeled pieces to recover the old receipt. For each boundary budget the tool returns the exact optimum, all tied layouts, and a witness codebook for each.

In the four-bit worked case with four statuses, one deletion and one surviving flip, the best worst lists with zero, one, two and three boundaries are 3, 2, 2, and 2. Two equal blocks achieve the one-boundary optimum, so exact position marking is unnecessary for this shortlist target. The archived examples also compare other bit lengths and flip budgets, and list the tied layouts instead of implying placement is always unique.

The independent test considers 112 layouts across 24 profile geometries. It reconstructs every candidate receipt backwards through positional embeddings, tests all codebooks, and compares both optimum list width and all tied boundaries. The primary solver reuses the unchanged published block-channel implementation; this release adds layout optimization. Finite synthetic study, up to five sent bits, no physical layer or downstream resolution claim.

```sh
python -I -B boundary_budget.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
