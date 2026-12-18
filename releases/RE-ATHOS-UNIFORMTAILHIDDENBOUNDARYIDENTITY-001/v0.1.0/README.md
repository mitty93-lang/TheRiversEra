# UniformTailHiddenBoundaryIdentity v0.1.0

If a status receipt arrives in fewer blocks than expected, the receiver may know a separator failed without knowing which one. UniformTailBoundaryFailureBudget assumes the surviving layout is reported. This release compares that informed receiver with one that sees only the ordered shortened chunks and their chunk count. The model allows either no failed separator or one failed separator. Independently it allows at most one deleted bit and one flipped surviving bit.

For a fixed status code and installed layout, represent a reported receipt by its failure state and chunk tuple. Hiding the state projects all those pairs onto their chunk tuple. A hidden-state shortlist is the union of the reported-state shortlists above that tuple. Identical explanations from the same codeword are counted once. Thus the hidden minimax list width cannot fall below the reported optimum, but a fixed codebook suffering a strict increase need not prove a gap after reoptimizing. The tool reports both optimized widths and, when available, a separate fixed-codebook counterexample.

The exact search compares every codebook. The independent inverse oracle enumerates candidate chunks and minimum mismatch embeddings separately in each surviving layout. It verifies both optimized objectives on 64 small geometries. The original block receipt engine is carried unchanged from its pinned MIT release. This is finite binary channel design, not equipment validation or wire overhead.

```sh
python -I -B seam_identity.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

Worked results (reported optimum, hidden optimum, and a strict fixed-book hidden peak when found):

- 1.1.1-0: [2, 2, 4].
- 1.1.1-1: [4, 4, None].
- 1.1.1.1-0: [1, 1, 4].
- 1.1.1.1-1: [3, 3, 4].
- 1.1.1.1.1-0: [1, 1, 4].
- 1.1.1.1.1-1: [2, 2, 4].
- 1.2.1-0: [1, 1, None].
- 1.2.1-1: [3, 3, None].
- 2.1.1-0: [1, 1, 4].
- 2.1.1-1: [3, 3, 4].
- 2.1.2-0: [1, 1, 4].
- 2.1.2-1: [2, 2, 4].
