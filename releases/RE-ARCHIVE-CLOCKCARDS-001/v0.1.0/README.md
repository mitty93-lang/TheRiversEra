# ClockCards Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Purpose

An offline fictional classroom exercise authoring matching cards for clock-offset notation. A teacher provides invented timestamp spellings in a fixed January 2000 practice calendar and explicit pairs to compare. The tool creates a worksheet with questions and a separate answer key with exact normalized UTC spellings, equal-value groups and signed differences, including fractions of a second up to 18 digits. Unlike original OffsetFolio's list normalization, ClockCards adds a reproducible teaching artifact with stable card IDs, explicit pair exercises and answers. Unlike calendar-date chronology exercises, this is offset equivalence and exact fractional arithmetic. No actual events, real people's records, time logs, device clock activity, event reconciliation or tracking.

## Installation and use

Extract to a writable local directory. Python 3.10+ standard library; Windows use py -3. No network or accounts.

    python -B studio.py review examples/lesson.json
    python -B studio.py build examples/lesson.json clock-lesson.zip
    python -B studio.py verify examples/lesson.json clock-lesson.zip

The fictional example provides four invented timestamp spellings. Three represent the same clock reading in UTC, despite different calendar days within the local notation, trailing zeroes and opposite offsets. The remaining card differs by one quintillionth of a second (1 divided by 10 to the power 18), and retains its original negative-zero designator. This demonstrates precise arithmetic without claiming any physical measurement resolution. The worksheet contains the invented cards and pair questions only; the answer key contains all normalized values and signed answers. The report contains grouping and the exact source designators. Print worksheet.md alone for the class, keep answer-key.md for checking. Source JSON and per-file digest manifest are also included.

## Author a lesson

Copy the supplied JSON. Exact top-level fields: title, cards, questions. Title printable, trimmed, 1–100 characters. Provide 2–60 cards, each with unique id (lowercase ASCII letter followed by lowercase letters, digits or hyphens, max32) and text. Each text is an invented January 2000 clock notation starting 2000-01-, in the original OffsetFolio-supported RFC3339 subset. This fixed educational calendar is intentional; do not use actual logs or event records. Required date and time, seconds, optional decimal fraction of 1–18 digits, and Z/z or numeric offset ±HH:MM. Gregorian date/time component validation and numeric offset validation supplied by original native parser; leap seconds rejected. Negative-zero offset retained separately as an unknown-local-offset signal, not silently converted to a known local timezone. The UTC value itself is normalized. The sign and offset determine arithmetic only; the source spelling is preserved exactly. Up to 120 explicit pairs each with left and right card IDs, different cards, no duplicate ordered pair. Reversed pair is allowed and reverses the signed difference. Unknown fields, duplicate JSON keys, invalid UTF-8, nonfinite values and invalid pairs are rejected; input maximum100000 bytes.

## How the answer key works

Original native OffsetFolio audit normalizes every card's UTC notation without rounding subsecond precision. Equal normalized UTC strings are grouped and mapped back to stable card IDs. For each pair, the new wrapper expresses normalized whole seconds using Gregorian calendar-day arithmetic and fractional seconds exactly as rational numbers. It reports right minus left; positive means left earlier, negative left later, zero equal. Values represented by different strings can compare equal. The answer uses the signed rational, not a floating-point timestamp or a lexical sort. The arithmetic intentionally does not determine real timing precision, event occurrence, cause, identity, current zone or device synchronization. Both texts and original source designators are preserved.

## Output, integrity and recovery

Build writes a fresh local ZIP only and refuses overwrite, symlink or missing parent. Files: source.json exact supplied bytes, worksheet.md, answer-key.md, report.json, manifest.json. Verify regenerates the complete deterministic packet from the independently held source and rejects any difference, including a rehashed modified answer key. Keep the trusted source for independent replay; make new versions by copying and changing the source and using a new output filename. No DB, network or time service. Invalid input/output/replay yields exit2; a successful classroom artifact exit0. A digest alone is not an authenticity signature against someone controlling both input and output.

## Qualification

    sha256sum -c SHA256SUMS
    python -B -m unittest -v
    (cd upstream && python -B -m unittest -v)
    python -OB package.py fresh.zip

Five integrated tests include 144 independently constructed fractional/offset comparisons across ordinary and day rollover boundaries, explicit bad-date/offset/precision/pair holds, actual CLI and altered-packet rejection, optimized missing entrypoint rejection. Four original native tests remain unchanged. Packager requires a fixed complete independent member inventory and original manifest/attribution pins, rejects symlink and stale/extra/missing entries, fixes ZIP metadata and refuses overwrite. Reproduce using the same Python compression library.

## Source and rights

Original RE-ARCHIVE-OFFSET-001 OffsetFolio v0.1.0 exact upstream source and MIT/NOTICE preserved. Added work attributed to Synthicsoft Labs LLC under canonical first-party attribution. See PROVENANCE.md. Private candidate.
