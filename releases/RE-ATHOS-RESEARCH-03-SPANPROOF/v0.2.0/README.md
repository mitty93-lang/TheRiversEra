# ATHOS SpanProof Interval-Set Workshop v0.2.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

The Rivers Era · RE-ATHOS-RESEARCH-03. A local classroom workbench for inspecting two abstract collections of half-open rational intervals over the same finite number-line window. The original SpanProof calculates a single integer interval coverage histogram. The workshop preserves that calculation for each collection after an exact common-denominator conversion, adds a shared partition, and separates their set union, intersection, symmetric difference and depth-pair categories. Learners can compare multiple invented worksheet cases in one reproducible study, print the results, and verify the exact evidence ZIP from its source.

This is a mathematical worksheet for invented number-line examples, distinct from planar area (two dimensions), interval arithmetic (uncertain operations), and finite subset ranking. It makes no decisions about schedules, locations, hardware, people or real operations.

## Install and quick start

Python 3.10 or later; no third-party dependencies, account or network. Extract into a private writable folder. On Windows use py -3 in place of python if needed.

    python -B workshop.py study example.json
    python -B workshop.py export example.json evidence.zip
    python -B workshop.py verify example.json evidence.zip

The study prints structured JSON. Export creates a new ZIP only; verify regenerates its exact contents and compares bytes, reporting its SHA-256. Open report.html extracted from the evidence archive in a local browser for a print-friendly labeled table. The segments.csv file lists intervals as exact rational strings; report.json gives the native per-set summary and combined measures. The input.json member is the exact source bytes; SHA256SUMS pins every other member.

## Reproducible example

Save this as lesson.json:

    {"cases":[{"id":"case-example","window":["0","4"],
      "left":[["0","2"],["1","3"]],
      "right":[["2","4"]]}]}

Run:

    python -B workshop.py study lesson.json

The left collection covers 3 units (one unit covered twice); the right collection covers 2 units. Common partition cells are [0,1) with left/right depths 1/0, [1,2) with 2/0, [2,3) with 1/1 and [3,4) with 0/1. Left-only length is 2, right-only length 1, both length 1, neither length 0. Union length 4, symmetric difference 3, intersection over union 1/4. The same rational representation works with fractional endpoints: the supplied fixture includes clipping at a negative half and a wholly outside interval; empty collections produce undefined intersection-over-union (JSON null).

## Input contract and semantics

Source is UTF-8 JSON up to 128 KiB. Root requires exactly cases, an array of 1–16 cases. Each case contains exactly id, window, left, right. ID is unique within the study, case- followed by 1–40 lowercase letters, digits, underscores or hyphens with first suffix character alphanumeric. window is two strings with increasing endpoints. Each collection has 0–64 spans, every span represented by two exact increasing endpoint strings. Input grammar permits signed decimal integer strings with up to ten digits, optionally followed by a decimal point and one to six digits or a slash and positive integer denominator up to six digits; negative zero normalizes to zero. Boolean, numeric JSON literal and malformed rational values reject. Duplicate object keys and unexpected fields reject. Overlapping spans, exact duplicates and adjacent spans are permitted: each input span contributes one to depth. Input order is immaterial to geometry but changes its source receipt.

All intervals are half-open, [start,end), so touching spans share no positive-length intersection. Native clipping applies at window boundaries. Out-of-window spans contribute no measure. A common integer denominator scale (LCM of reduced denominators) must be at most 1,000,000; scaled endpoints must have absolute value at most 10^12, preserving the native arithmetic bound. If either limit is exceeded, choose a simpler invented rational example. The software never rounds coordinates. Results give lengths, not counts of lattice points. An isolated endpoint has zero length and does not create another segment.

    Exact source bytes -> strict case validation -> Fraction endpoints
      -> common denominator scaling -> original SpanProof independently on left/right
      -> exact inverse scaling -> common sorted boundary partition
      -> depth pair and membership categories -> JSON/CSV/static HTML
      -> deterministic evidence ZIP -> exact-byte replay

## Output schema

report.json has schema athos.spanproof-workshop.v1, credit, source_sha256, cases. Each case includes id, window, integer_scale, left_native, right_native, segments, categories, union_length, symmetric_difference, intersection_over_union, depth_pair_lengths.

Each native view contains segments [lo,hi,depth], covered_units, gap_units, overlapping_units (depth greater than 1), peak_concurrency, outside_spans and clipped_spans. First three lengths use exact rational strings in original coordinate units. Counts remain integers. A combined segment contains lo, hi, left_depth, right_depth and category (left_only, right_only, both, neither). Combined segments cover the entire window in increasing order, including gaps. Adjacent equal-depth native segments merge; combined boundaries arise from either native view. categories gives four exact total lengths; depth_pair_lengths groups measure by strings "left_depth,right_depth". Union length is window length less neither, symmetric difference is left-only plus right-only, and intersection-over-union is both/union or null if union is empty. No normalization to percent or ranking is performed. Each case is independent.

segments.csv contains case,lo,hi,left_depth,right_depth,category. Values are restricted exact numeric or case/category tokens: negative fraction text is a signed mathematical quantity. Spreadsheet software may auto-convert rational strings; import as text or prefer report.json to preserve exact strings. HTML displays categories and segments without scripts or remote resources.

## CLI reference and errors

    workshop.py study SOURCE
    workshop.py export SOURCE ARCHIVE
    workshop.py verify SOURCE ARCHIVE

Each command reads a regular local source file (no symlink). study accepts no archive; export and verify require it. Export refuses existing paths. Verify refuses changed/missing/symlink archives and reconstructs the ZIP directly from SOURCE, including exact input bytes; it does not unpack an arbitrary file. A successful command exits 0 and shows JSON. Invalid input, unsupported scale, filesystem failure or mismatch exits 2; argparse also uses 2 for argument errors. Recompute source after edits and export a new archive, not overwrite an earlier study. Keep exact input, archive, software version and local runtime together for replay. Byte reproducibility is qualified using the included implementation and same compression runtime. Checksums detect differences but do not sign authorship. No external storage is accessed; do not include real personal or proprietary records in input.

## Build, tests and rights

    python -B -m unittest -v test_workshop
    (cd native && python -B -m unittest -v)
    sha256sum -c SHA256SUMS
    python -B package.py ../rebuild.zip

Five integrated tests cover the exact worked example, independently enumerated 576 pairs of synthetic interval collections on half-step windows with depth and membership reference counts, invalid scale/shape/IDs, UTF-8-only input enforcement, exact CLI export and tamper rejection. Seven original native tests remain unchanged. The deterministic package includes the original public ZIP and exact native members with original MIT license and notice, plus the canonical custom attribution grant for first-party additions.

Original public tranche-03 source: https://github.com/mitty93-lang/TheRiversEra/blob/311259f83c93d3a4d231bbc05e1c6b27483be5a5/releases/RE-ATHOS-RESEARCH-03/v0.1.0/spanproof.zip (SHA-256 47f1ef8f578e25eb4f42dab02f655337a36f1e86d6240f3e3dd0e7b236a4e539). Attribution: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. The original source is unmodified; use its previous documentation independently.
