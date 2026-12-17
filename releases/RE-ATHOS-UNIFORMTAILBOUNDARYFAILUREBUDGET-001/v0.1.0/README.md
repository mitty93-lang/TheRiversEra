# UniformTailBoundaryFailureBudget v0.1.0

A block boundary can tell a status receiver where to look for a missing digit. What if one installed boundary stops distinguishing its two adjacent blocks, and the receiver knows which boundaries remain? This release adds a second fault layer to UniformTailDeletionBoundaryBudget: a single codebook and installed boundary layout must work with all boundaries intact and with any one boundary absent. The receiver is told the surviving layout. It still sees only the shortened strings of its surviving labeled blocks.

The primary solver considers each installed layout and each complete four-or-fewer-word codebook. Each surviving layout has its own receipt table; the status list does not pool layout states because the receiver knows the state. It records the maximum list size across all feasible receipts and all boundary failures and minimizes that maximum over shared designs. Optimizing a fresh codebook after a boundary failure would answer a different question. The solver returns an installed layout, one codebook, and an actual boundary-state/receipt witness.

The independent oracle starts from every possible shortened block string, computes the minimum number of surviving flips over all positional embeddings, then tests every codebook against all possible known boundary states. It checks 72 parameter geometries. The existing block receipt engine is carried byte-for-byte from a pinned MIT release.

This is a finite synthetic model for at most five sent bits and four statuses. It does not claim that a receiver can always infer failed boundary identity, or account for physical delimiters or transmitted side-information bits.

```sh
python -I -B boundary_failure.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

For four bits, one loss and one flip, the exact robust worst lists under zero through three installed boundaries are 3, 3, 3, 3.
