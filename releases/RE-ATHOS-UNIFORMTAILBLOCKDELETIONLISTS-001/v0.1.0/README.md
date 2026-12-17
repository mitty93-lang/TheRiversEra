# UniformTailBlockDeletionLists v0.1.0

Knowing exactly where a bit vanished can shrink a worst-case status shortlist. What if the receiver learns only the block in which a loss occurred? This extension models fixed, labeled blocks. The receiver gets a separate shortened string from each block, with empty blocks retained. Bits still appear in order within each block. A single loss can thus be localized without revealing its exact coordinate.

One block is the unmarked deletion channel; singleton blocks are equivalent to fully marked erasures. Refining a partition can only help: concatenate the finer pieces to obtain the coarser receipt, so each coarse compatible set is the union of compatible sets for its finer preimages. This inequality holds for every codebook and thus after minimizing separately. The solver reports the exact minimal worst-case shortlist, an optimal complete codebook, and a worst block-labelled receipt. It counts each possible original once, even when more than one deletion path explains the receipt.

The independent reference starts from candidate block receipts and computes the least possible flip count over every embedding within each block. It then enumerates full codebooks and compares the resulting optimum and witness membership on 72 small geometries. The method is exact on at most five positions and four statuses. These are finite channel comparisons, not physical deployment claims.

```sh
python -I -B block_list.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

Worked results (hyphen-separated block widths, then flip budget):

- 1-1-1-0: 1.
- 1-1-1-1: 3.
- 1-1-1-1-0: 1.
- 1-1-1-1-1: 2.
- 1-1-1-1-1-0: 1.
- 1-1-1-1-1-1: 2.
- 1-1-2-0: 1.
- 1-1-2-1: 2.
- 1-2-0: 2.
- 1-2-1: 4.
- 1-2-2-0: 1.
- 1-2-2-1: 2.
- 2-2-0: 1.
- 2-2-1: 2.
- 2-3-0: 1.
- 2-3-1: 2.
- 3-0: 2.
- 3-1: 4.
- 4-0: 1.
- 4-1: 3.
- 5-0: 1.
- 5-1: 2.
