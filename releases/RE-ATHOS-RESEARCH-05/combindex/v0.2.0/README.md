# ATHOS CombIndex Workbook v0.2.0
CombIndex finds a numbered combination or determines the position of a chosen subset, using zero-based lexicographic order. It is a classroom guide to the binomial coefficient as a counting tool, including sets too large to enumerate in full. For five available values and subsets of size three, index 6 is [1,2,3] and there are 10 subsets altogether.

Run `python combindex.py example.json` with Python 3.11+. Provide n (up to 512), k (at most n) and exactly one of rank or sorted subset. Empty subsets are valid and have rank zero. Tests compare both directions with direct enumeration for every subset for n=0 through 9 and verify a large round-trip. Created by Adam Joseph Rivers, CEO and Founder, Synthicsoft Labs LLC. Finite educational computation.

## Disjoint exact quotas
See [quota ranking](QUOTA.md) for constrained prefix counts and random access to subsets.

## Inclusive quota intervals
[Interval ranking](INTERVAL.md) uses exact prefix coefficient counts to support bounded rather than fixed quotas.

[Prefix rank interval](PREFIX.md): exact contiguous shard for a selected
prefix under fixed-size color quota intervals.

[Conditioned subset index](CONDITIONED.md) ranks and unranks the exact
subset family after specifying required and prohibited positions.


## Complete exact combinatorial workbook

The unified native worksheet executes five distinct operations: unconstrained
rank/unrank, exact color quotas, interval quotas, prefix rank ranges, and
required/excluded-position conditioning. All calculations use exact integers.
Each query specifies an ID, an operation and its input. The result preserves
the order, input digest and exact native outputs. Duplicate IDs, unknown
operations and invalid constraints reject the entire workbook. No external
dependencies or network. Use the supplied five-query example:

    python -B combindex_workbook.py workbook-example.json
    python -B combindex_workbook.py workbook-example.json --verify WORKBOOK-RESULT.json
    python -B -m unittest discover -v
    python -B package.py ../CombIndex-Workbook-v0.2.0.zip

All 18 regression and integrated tests passed: 1,272 conditioned round
trips, 693 infeasible conditions, 8,176 interval cases, 188,410 exact
prefix ranges including empty families, 21,845 quota comparisons, and
original direct enumeration. This is an additive upgrade of the original
[CombIndex v0.1.0](https://github.com/mitty93-lang/TheRiversEra/blob/311259f83c93d3a4d231bbc05e1c6b27483be5a5/releases/RE-ATHOS-RESEARCH-05/v0.1.0/combindex.zip).
The original public ZIP SHA-256 is
4209acd7c04b2a553a061727894279cc694306dc322306a50ed591de44e8de8e.
Original MIT grant and notice are preserved. New first-party code:
LicenseRef-NULLIFY-Attribution-1.0, exact full text included.
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
https://github.com/mitty93-lang/NULLIFY.
