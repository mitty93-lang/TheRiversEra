# ChartTeller Revision Review Workshop v0.2.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

**The Rivers Era · RE-ACCESS-004.** Teach how to review two editions of a chart from its original data and metadata. The original ChartTeller generates individual descriptions, extrema, cadence and labeled table views. This additive local workshop identifies exact dated cell differences between revisions, separates absent rows and columns from missing observed cells, and prevents numeric subtraction across changed units. It preserves the original individual views while adding a printable version comparison. It is a fictional-data educational exercise, not image analysis or accessibility conformance certification.

## Setup and complete workflow

Python 3.10+ standard library; extract the archive into a private writable folder. No network, account or dependencies. Use python3 or py -3 as appropriate.

    python -B review.py report before.csv before-meta.json after.csv after-meta.json
    python -B review.py export before.csv before-meta.json after.csv after-meta.json study.zip
    python -B review.py verify before.csv before-meta.json after.csv after-meta.json study.zip

Report prints the complete JSON, export creates a new exact local review ZIP, verify reconstructs that ZIP and checks exact bytes. Open review.html from the ZIP for the labeled comparison; before.html and after.html are unchanged native individual chart descriptions and data tables. cells.csv is a tidy comparison and review.json preserves exact structured facts. The ZIP includes exact four input files and a checksum manifest of nine payload members; no file is uploaded.

## Fully runnable small case

Save these four files as mini-before.csv, mini-before.json, mini-after.csv, mini-after.json:

mini-before.csv:

    date,A
    2020-01-01,0
    2020-01-02,

mini-before.json:

    {"title":"Toy A","units":{"A":"tokens"}}

mini-after.csv:

    date,A
    2020-01-01,1.5
    2020-01-03,0

mini-after.json:

    {"title":"Toy B","units":{"A":"tokens"}}

Run:

    python -B review.py report mini-before.csv mini-before.json mini-after.csv mini-after.json

The output includes 2020-01-01 / A status value-changed, exact delta "3/2"; 2020-01-02 / A missing-to-absent-date; 2020-01-03 / A absent-date-to-observed. The latter two have null delta. Title changed from Toy A to Toy B. Zero is an observed number, not a missing value. In the included multi-series example, Tally changes from 2 to 3 on the first date; the missing Tally value on the second date becomes 0; Length changes units from marks to segments and both common observed cells report unit-changed with no delta. Old is removed, New is added, and one date is removed and another added.

## Input and architecture

Syntax review.py MODE BEFORE_CSV BEFORE_META AFTER_CSV AFTER_META [ARCHIVE]. MODE is report, export or verify. Archive argument is omitted for report and required for export/verify. Each input is an explicit regular local file, no symlinks, maximum 128 KiB (131,072 bytes). Use UTF-8 or UTF-8 with BOM. CSV first header date, followed by 1–8 unique case-insensitive series names per snapshot; 1–500 date rows; date order strictly increasing ISO YYYY-MM-DD. Cells accept decimal strings per original ChartTeller grammar (up to 13 integral digits, 14 fractional digits, magnitude <= 10^12), or blank. Metadata JSON requires title and units mapping exactly matching all series. Optional chart_type line, bar, area or scatter; expected_step_days integer 1–366. Labels are printable trimmed strings 1–100 characters. Duplicate metadata keys, repeated dates, inconsistent widths, invalid values and units reject.

    exact four local input bytes
      -> original ChartTeller validation and individual exact description
      -> union of exact dates and exact series labels
      -> compare cells present in at least one snapshot
      -> exact Fraction delta only for common observed values with equal unit text
      -> labeled static HTML / CSV / JSON
      -> deterministic review ZIP / exact byte verification

No inferred alignment, interpolation, renaming, unit conversion or missing-value filling. A series absent from a snapshot takes state absent-series even when that date is also absent; absent-date applies when series exists but date does not. Coordinates absent in both snapshots are omitted, avoiding invented cross-product cells. Case-only aliases across snapshots remain separate, explicitly flagged for human review. Metadata changes track title, declared chart type and expected cadence, separate from numeric differences.

## Output schema

Review JSON schema chartteller.revision-review.v1; credit fixed attribution; input_sha256 maps four archive input names to exact-byte hashes. Before and after are full native description packets: title, period, date_rows, chart_type, expected_step_days, cadence_breaks, series summaries and normalized data rows. Metadata_changes records changed title/chart_type/expected_step_days with before/after values. Series_added and series_removed are exact labels; units_changed lists same-label differing units with before/after strings. Case_aliases lists exact labels that match case-insensitively across snapshots, not automatically joined. Date_rows_added and date_rows_removed list ISO date row changes. Status_counts maps each emitted status to its count. Cells are sorted by ISO date then exact series label.

Each cell has date, series, before and after objects (state and value), before_unit and after_unit (unit string or null), status and delta. A state is observed with normalized exact decimal value string, missing with null value, absent-date with null value, or absent-series with null value. Common observed equal-unit values yield unchanged or value-changed and rational delta after minus before (integer or numerator/denominator). Common observed differing units yield unit-changed/null delta. The same non-observed state yields unchanged-state/null; different states use before-state-to-after-state with null delta. Receipt_sha256 hashes canonical report JSON excluding that field. CSV duplicates state, value, unit and status columns; potentially formula-like label/unit strings receive a leading apostrophe in generated cells.csv when their Unicode NFKC-normalized text starts with =, +, -, or @ (including the four full-width forms). Exact original label/unit text remains unchanged in JSON and HTML; all raw input CSV/JSON members are copied byte-for-byte and are not rewritten or sanitized. This transformation applies only to generated cells.csv label/unit fields. Blank CSV fields correspond to null values; status columns explain them. HTML uses textual state labels, table captions and row/column headers; actual assistive-technology conformance is not evaluated.

## Privacy, backups, compatibility, troubleshooting

The report and ZIP contain the exact four input files, labels and values, so use fictional or non-sensitive classroom inputs. Keep source worksheet files and archives in a private writable local folder; nothing is transmitted automatically. Export refuses existing paths, verification rejects a changed or symlink ZIP, rejected input exits 2 and prints a concise error; successful report/export/verify exits 0. Preserve exact source input bytes, ZIP, source version and runtime separately as local backups; changing input whitespace changes its SHA-256. ZIP exact reconstruction is qualified using the same runtime and compression implementation; other implementations can produce different compressed bytes. The checksum manifest checks each payload separately and is not a signature.

## Qualification and rights

    python -B -m unittest -v test_review
    (cd legacy && python -B -m unittest -v)
    sha256sum -c SHA256SUMS
    python -B package.py replacement.zip

Six new tests include 100 independently enumerated literal coordinate combinations over observed, zero, missing and absent states, differing units and exact delta; supplied multi-series case, alias and ASCII/full-width Unicode spreadsheet formula neutralization, invalid input, exact CLI output/archive replay and tamper rejection. Twelve unchanged original native tests also pass. All 13 prior original files are byte-identical in the legacy namespace and preserved original ZIP. Original and new MIT terms and canonical attribution grant remain included. See PROVENANCE.md and NOTICE.
