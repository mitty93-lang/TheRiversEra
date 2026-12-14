# EditTrace v0.1.0

See the minimum insertions, deletions and substitutions needed to change one text into another. EditTrace prints one shortest edit sequence and retains unchanged characters so it can be replayed. Use it for spelling examples, text-cleanup demonstrations or teaching dynamic programming.

    python edittrace.py kitten sitting
    python -m unittest -v

The example needs three edits. All edits cost one and transposition is not a single operation. There is no normalization, case folding, or grapheme clustering. Inputs are at most 512 Unicode code points each. The tool works offline with Python 3.10+ and does not modify any files. For sensitive text, use the local Python function instead of putting the content in shell history.

[Wagner and Fischer (1974)](https://doi.org/10.1145/321796.321811) developed the dynamic-programming formulation. An independent breadth-first search through possible edits verifies 961 short text pairs and each emitted sequence is reconstructed.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
