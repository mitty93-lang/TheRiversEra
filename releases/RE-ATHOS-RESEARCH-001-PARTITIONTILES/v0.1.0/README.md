# ATHOS PartitionTiles Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. The Rivers Era abstract mathematics education.

## Purpose

A classroom worksheet for comparing different authored partitions of a single frozen set of symbolic number tiles. Each partition must contain each tile exactly once. The total sum of squared deviations and grand mean remain the same, while within-group and between-group components can differ. Native VariancePartition calculates the exact decomposition; this worksheet adds explicit fixed tile membership, per-group contributions, alternate declared partitions and deterministic portable replay. It does not search for a best partition, perform statistical inference or describe any real group or physical quantity.

## Run

Extract to writable local folder. Python 3.10+ standard library; no account or network.

    python -B partitiontiles.py build EXAMPLE.json lesson.zip
    python -B partitiontiles.py verify EXAMPLE.json lesson.zip 954415e8ecd6ffcb47de2884530fb04597de23251e419addd5c03aed4c98de56

For another source use the digest printed by build. Open worksheet.txt for printable results. Example tiles 1,2,3,4 have grand mean 5/2 and total 5. Adjacent groups [1,2] and [3,4] produce within1, between4; crossed [1,4] and [2,3] produce within5, between0; singleton [1] and [2,3,4] produce within2, between3. All total5. No real records or measurements.

## Author the worksheet

    {"schema":"athos.partitiontiles.lesson.v1","title":"Number tile activity","tiles":{"a":1,"b":"3/2","c":5},"partitions":[{"id":"first","groups":{"one":["a"],"two":["b","c"]}}]}

Save as activity.json and build activity.json activity.zip. Exact root schema/title/tiles/partitions, UTF-8 JSON <=64 KiB and unique keys. Title printable trimmed 1–120 characters. 2–100 named tiles, exact bounded integers or quoted fractions or decimals; booleans, floats, nonfinite values reject. Tile/group/partition IDs lowercase letter then lowercase letters/digits/hyphens max40. 1–20 partitions, each exact id/groups, 2 or more nonempty groups and each tile included once. Every grouping authored by the learner; duplicates, omitted or unknown tiles reject, not silently repaired.

For group G, mean is sum of its tile values divided by its count. Within contribution is sum of squared differences from its own group mean; between contribution is group count times square of deviation of that mean from the grand mean. Native totals are exact fractions, with between-share null when total is zero. Output preserves given named membership, the grand mean, total invariant, each group's contributions, and native degrees of freedom. No ranking or statistical decision. Using multiple partitions is a comparison exercise; no optimization.

## Packet and recovery

- lesson.json exact source bytes.
- report.json schema, author credit, source SHA, tile count, grand mean, total squared-deviation invariant, each partition ID, native exact result and named memberships with counts/means/contributions.
- worksheet.txt printable exact comparison.
- manifest.json SHA256 values for the three payloads.

Build and verify share one 8 MiB packet limit. Build checks the completed packet size in memory before opening any output; an unsupported packet exceeds this limit and leaves no output. Build writes a fresh absent ZIP and prints SHA, exit0. Verify takes the independently retained digest and exact source, rebuilds and compares every byte. Incorrect digest, altered/re-pinned packet, malformed input or occupied output exits2. Keep original source with packet; digest is not authentication. Interrupted writes can leave incomplete new output; use another absent path. No external or physical operation.

## Tests and rights

    python -B -m unittest -v
    (cd upstream && python -B -m unittest -v test_variancepartition.Partition.test_pairwise_oracle test_variancepartition.Partition.test_zero_and_invalid)
    sha256sum -c SHA256SUMS
    python -OB package.py fresh.zip

Five integrated tests, including 1,134 independent pairwise rational cases, completeness holds, real CLI replay and the exact fictional STRESS.json regression (57,918-byte input; approximately 1.9 MB packet), including output-cap rejection before file creation. Two selected unchanged original synthetic tests include 150 independent synthetic cases. Historical measured fixtures, result and full original ZIP deliberately excluded, only exact original mathematical source, test source, MIT and notice retained. Deterministic same-runtime archive with fixed allowlist/native pins. See PROVENANCE.md, LICENSE, NOTICE, LICENSE-SYNTHICSOFT-ATTRIBUTION.
