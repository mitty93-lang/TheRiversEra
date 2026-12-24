# ATHOS BlockProfile Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Purpose

A classroom exercise for grouping distinctly numbered paper tiles into unnamed groups. Enter the number of tiles and allowed group sizes, compare exact counts by size profile and number of groups, and ask to see a particular grouping in a selected size profile. The original BlockWitness counts by number of groups; this worksheet separates different size profiles with the same block count and provides reproducible examples of actual labeled groupings. Ferrers counts shapes of unlabeled integer partitions; here each tile has its own identity. This is abstract educational combinatorics only.

## Start

Extract the source ZIP locally. Python 3.10+ standard library only, no network or dependencies.

    python -B blockprofile.py study EXAMPLE.json paper-report.json
    python -B blockprofile.py verify paper-report.json ACTUAL_SHA256

Copy the exact digest printed by study for ACTUAL_SHA256. The example uses six distinct numbered tiles with allowed sizes two and three. Ten groupings divide into two triples; fifteen divide into three pairs. The first pair-profile witness index 0 is among those 15; index 14 is the last (1 with 6, 2 with 5, 3 with 4). Index 15 is unavailable; a [4,2] profile is also unavailable because size 4 was not allowed. The empty case contains one empty grouping. Create a fresh lesson and output filename for a revision.

Minimal lesson:
```json
{"schema":"athos.blockprofile.lesson.v1","cases":[{"id":"case-mini","items":3,"allowed_sizes":[1,2],"requests":[{"profile":[2,1],"index":0}]}]}
```
This has three groupings with profile [2,1] and one with profile [1,1,1]. The requested first grouping is [[1,2],[3]]. Tile labels are integers 1–3.

## Source and exact method

UTF-8 JSON <=32 KiB. Root fields exactly schema and cases. 1–8 case objects with exact fields id,items,allowed_sizes,requests. Distinct case IDs begin case- followed by a lowercase letter and up to 29 lowercase letters/digits/hyphens. items integer 0–8. allowed_sizes list of 0–8 distinct integers 1–8, may contain sizes larger than item count (unused). Empty allowed list yields no grouping for positive item count. requests list 0–16 exact objects profile and index. profile is a descending list of positive sizes summing to item count, with empty list only for zero items. Sizes need not be allowed: such a well-formed request returns unavailable. index integer 0–1,000,000. Duplicate requests, negative indexes and malformed inputs reject.

The worksheet enumerates canonical restricted-growth words: start with block label zero; each successive tile may join any existing block or create the next block label. This leaves block labels ordered by first appearance, and excludes permutations of block names. Within each profile, word order is lexicographic; witness selection is zero-based. Profile counts are independently checked against n! / [product (size!) × product (multiplicity of each size)!]. The unchanged native BlockWitness independently checks total and count by block number for each case. No random sampling, approximation, named roles or real organization of people.

## Report and replay

The deterministic JSON report includes schema, credit, source_base64, source_sha256, engine_sha256 and blockwitness_sha256. Each case records items, allowed_sizes, total, by_blocks (zero-based block-count array), profiles (descending size lists and counts), and requested examples. Each request contains profile,index,count,status,restricted_growth and groups. Unavailable examples have null word/groups. A selected empty example has empty lists. Restricted-growth block labels use zero-based integers; groups display one-based tile labels. Every tile occurs exactly once, no order is attached to the group labels themselves.

Study exclusively creates a new report. Verify checks an independently retained report digest and recomputes exact bytes from embedded source using matching software. Invalid fields, conflicting output, byte/digest mismatch exit 2; valid completed studies including unavailable requests exit 0. Use fresh output names and retain original source and exact software. Digest is integrity evidence, not identity or signature. No public or external actions.

## Qualification and licensing

    python -B -m unittest -v
    sha256sum -c SHA256SUMS
    python -OB package.py fresh.zip

Independent test uses combinations to choose a block containing the least remaining tile (a different enumeration), then compares every canonical word per permitted-size subset for 0–8 tiles, every analytic profile count and representative grouping reconstruction. 511 allowed-size cases and 228,292 repeated grouping memberships across those cases; five integrated tests including native CLI replay, repinned changed report refusal, malformed input and optimized package main-entry omission. Three original native BlockWitness tests can run inside a clean extraction of upstream/. Fixed package member allowlist and original/rights pins, deterministic ZIP ordering and timestamps; compression implementation can affect bytes.

Original public BlockWitness ZIP and all twelve original files, including original MIT and notice, are retained unchanged. New first-party work has canonical additional Synthicsoft attribution. See PROVENANCE.md and licenses. Invented numbered classroom tiles only, no operational or physical application.
