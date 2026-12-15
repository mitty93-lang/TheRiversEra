# PartitionWitness v0.1.0

Count how many unordered ways a total can be built from allowed positive parts. Choose whether each part size can recur or can be used at most once. This is useful for checking combinatorics examples and small integer feasibility specifications without listing every combination.

Run `python3 -I -B partitionwitness.py EXAMPLE.json`. Supply a total between 0 and 3,000, unique positive allowed parts, and a boolean distinct mode. The empty sum has count one. Invalid input exits 2 without JSON. The tool counts integer decompositions; it does not schedule or operate anything.

[NIST DLMF §26.2](https://dlmf.nist.gov/26.2) publishes 42 partitions of 10; [§26.9](https://dlmf.nist.gov/26.9) covers restrictions. The coefficient update processes each part size once. Ascending cumulative totals allow repeated use of the current part; descending order permits at most one use. Independent Cartesian-product enumeration of multiplicities checks 170 exact constrained cases.

ATHOS public mathematical research, 2026-12-15 12:10:07 UTC. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
