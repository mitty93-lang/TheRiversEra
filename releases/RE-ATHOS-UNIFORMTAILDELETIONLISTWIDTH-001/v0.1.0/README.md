# UniformTailDeletionListWidth v0.1.0

A missing status bit can be marked by an asterisk, or the receiver can see only a shorter sequence and not know which position vanished. UniformTailStatusListWidth assumed the missing positions were marked. This release compares that channel with unmarked deletions, using the same sent length, loss count, optional flips of surviving bits, and number of distinct statuses.

For each candidate binary codebook, enumerate the received strings from every codeword and count how many plausible originals can produce each string. For the unmarked channel, preserve the order of surviving bits and deduplicate alternative deletion paths from the same original: a list counts plausible messages, not explanations. Enumerating all codebooks finds the minimax list width and reports an actual worst receipt and its compatible codewords. No XOR normalization is used: arbitrary position-wise translations need not preserve the unmarked channel.

For a given codebook, dropping the asterisks from a marked receipt can merge different visible masks. Consequently the unmarked channel cannot give a smaller worst shortlist, even after both codebooks are optimized separately. The exact archived fixtures show when that bound is strict. The independent reference works backwards from every candidate received string: it tests marked receipts directly and tests unmarked receipts through all compatible positional embeddings. It compares optimized fronts and literal witness memberships on 48 configurations.

The tool is exact for the small declared menus (up to five sent bits and four distinct statuses). It does not infer channel probabilities, a downstream decision, or equipment performance.

```sh
python -I -B deletion_list.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

Worked exact minima (marked/unmarked):

- 2 bits, 0 flips: 2/3.
- 2 bits, 1 flips: 4/4.
- 3 bits, 0 flips: 1/2.
- 3 bits, 1 flips: 3/4.
- 4 bits, 0 flips: 1/1.
- 4 bits, 1 flips: 2/3.
- 5 bits, 0 flips: 1/1.
- 5 bits, 1 flips: 2/2.
