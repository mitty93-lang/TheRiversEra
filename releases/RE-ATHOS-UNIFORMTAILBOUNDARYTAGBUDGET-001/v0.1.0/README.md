# UniformTailBoundaryTagBudget v0.1.0

A receiver may not need the exact identity of a failed boundary. A short tag distinguishing groups of possible failures can be enough. This release optimizes how to group failed-boundary states for a fixed installed codebook. It fills the gap between the hidden and fully reported modes of UniformTailHiddenBoundaryIdentity.

State zero means every separator is intact; state i>0 means separator i-1 failed and its adjacent blocks merged. A tag corresponds to a subset of those states. For each observed chunk tuple, the receiver's shortlist is the union of the plausible original words over all states assigned that tag. Words are counted once even if multiple failure states explain the same receipt. The cost of a group is the maximum cardinality of that union over receipts. The full design minimizes the largest group cost for each available number of tags.

The program enumerates exact partitions using subsets and a canonical anchor state to avoid relabeling equivalent tags. It emits the tag assignment plus an attaining receipt and compatible messages in every group. An independent reference enumerates candidate chunk receipts backwards and checks every labeled assignment. The archived four-singleton, one-loss and one-flip codebook has worst list four with no tag and three with two tags, matching exact reporting of all states. This is one binary tag's worth of choices, not a wire-overhead or reliability guarantee. Tags may be sent only if a separate mechanism actually knows the failure state.

```sh
python -I -B boundary_tags.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
