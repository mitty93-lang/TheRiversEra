# UniformTailStatusListWidth v0.1.0

A status receiver need not always identify the sender's exact message. It can instead return a shortlist for a downstream reviewer. This study finds the best worst-case shortlist length when the receiver sees marked erasures and can also get surviving bits wrong. UniformTailJointFaultCodebook optimized full separation; here overlapping receipts are allowed and the objective is the maximum number of plausible originals for any receipt.

Count, for every possible received word, how many installed status codewords could emit it. The largest count is the shortlist size the receiver must be prepared to return. A common binary XOR on all codewords permutes the receipts while preserving marked positions and counts. Thus some optimum includes the all-zero word. The program enumerates every such normalized codebook, explicitly counts its receipts and returns an optimal codebook with a maximum-list witness.

For four statuses with one possible surviving flip and no erasures, the optimal list widths for lengths 2, 3, 4 and 5 are respectively 3, 2, 2 and 1. In this example, accepting two possible statuses saves two bits over mandatory unique decoding. A separate marked-erasure case is reproduced in RESULT.json. The reference enumerates every unnormalized codebook across 36 small geometries and computes membership by matching received text directly, including asterisks. It separately verifies every emitted worked witness.

This is exact finite binary mathematics for at most five positions and four distinct statuses. Shortlists do not guarantee downstream resolution or certify equipment.

```sh
python -I -B list_width.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
