# EclipseBuffer Classroom Cycle Workbook v0.2.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

**The Rivers Era / RE-SPACE-STORAGE-001, standalone classroom edition.** Compare fictional symbolic credits and debits in a finite sequence. Each case specifies an initial token count, a mathematical upper bound and a fraction of given tokens to credit. The named original project supplies conceptual lineage only. The historical artifact remains independently preserved with its original rights; this edition contains no original executable code, optimizer, predecessor archive, real-unit fixtures, or hardware/flight calculations.

## Classroom workflow

Use Python 3.10+ and the standard library. No account or network.

    python -B workbook.py report example.json
    python -B workbook.py export example.json study.zip
    python -B workbook.py verify example.json study.zip

Extract the generated study ZIP and open report.html for a printable case comparison, summary.csv for tabular reuse, and report.json for exact fractions and all labeled turns. The exact worksheet and four-file digest manifest are included. Use a fresh output name; export refuses overwrite. Verification reconstructs the same ZIP from the exact input and compares its bytes.

## Example

The fictional sequence gives 6, 0, 0 tokens and requests 2 tokens each turn. Case balanced starts at zero and declares upper bound 4, credits all tokens, finishes at zero and has no flags. Small-range has the same sequence but bound 3, so turn 1 is flagged above-limit even though the ending value is zero. Partial-credit credits only 3/4 and ends at -3/2, with turn 3 flagged below-zero. Positive-start begins at 2 with bound 6, finishes at 2 and has no flags.

## Architecture and schema

    explicit JSON worksheet -> strict classroom field validation
    -> direct exact rational prefix bookkeeping -> bounds and return flags
    -> report JSON / summary CSV / static HTML
    -> deterministic ZIP / exact-match verification

The schema is eclipsebuffer.classroom.v2. The turns array contains 2–8 objects with given and requested integer counts 0–9. Cases contains 1–12 objects. Each has unique lowercase label, initial and limit integers 0–20 (initial <= limit), and credited_fraction exactly one of "1", "3/4", "1/2". For each turn, ending value is starting value plus credited fraction times given tokens minus requested tokens. The ledger records the resulting signed mathematical value, without clipping or correcting it, and independently flags bounds. Returning to the start is separate from staying within bounds. No optimization, physical units, external quantities or generated recommendations occur.

## Troubleshooting and testing

Malformed input exits 2; unknown fields, duplicate keys, invalid token ranges and fractions reject. Existing output names and edited archives reject. Successful report/export/verify exits 0; flagged cases remain valid arithmetic reports.

    python -B -m unittest -v test_workbook
    sha256sum -c SHA256SUMS
    python -B package.py NEW.zip

Four tests include 2,187 separate closed-form quarter-token prefix comparisons, the supplied case matrix, invalid inputs and exact CLI archive verification. See PROVENANCE.md, LICENSE, NOTICE and LICENSE-SYNTHICSOFT-ATTRIBUTION for separate standalone rights and immutable historical lineage.

## Minimal runnable worksheet and output

Save the following UTF-8 text as mini.json. This is a complete valid worksheet:

~~~json
{"schema":"eclipsebuffer.classroom.v2","turns":[{"given":2,"requested":1},{"given":0,"requested":1}],"cases":[{"label":"one","initial":0,"limit":1,"credited_fraction":"1"}]}
~~~

Run:

    python -B workbook.py report mini.json
    python -B workbook.py export mini.json mini-study.zip
    python -B workbook.py verify mini.json mini-study.zip

The report prints the following essential case values (excerpt of stdout; the actual complete JSON also includes the input turns, declared case object, exact input and report digests, and credit):

~~~json
{
  "all_within": true,
  "ending_tokens": "0",
  "flagged_turns": [],
  "label": "one",
  "returns_to_initial": true,
  "turns": [
    {"credited":"2","end":"1","requested":1,"start":"0","status":"within","turn":1},
    {"credited":"0","end":"0","requested":1,"start":"1","status":"within","turn":2}
  ],
  "uncredited_tokens":"0"
}
~~~

The two resulting prefix values are 1 and 0; the sequence remains within the declared range and returns to its initial value. Exact digest strings depend on the precise input bytes, including whitespace and final newline.

## Command arguments and report field reference

Syntax: workbook.py MODE WORKSHEET [ARCHIVE]. MODE is report, export or verify. WORKSHEET is an explicit regular local UTF-8 JSON file, at most 32 KiB (32,768 bytes). Symlink inputs reject. ARCHIVE is required for export and verify, and must be omitted for report. Export creates a new local file exclusively; verify accepts only a regular, non-symlink local file whose bytes match the exact reconstructed archive. Stdout is JSON on success, stderr contains a short rejection on failure. Export/verify stdout has archive_sha256 (hex digest of the exact generated or verified ZIP) and mode.

Report fields:

- schema: constant eclipsebuffer.classroom.report.v2 identifies this report format.
- credit: fixed author attribution.
- worksheet_sha256: SHA-256 digest of exact worksheet bytes, not normalized JSON.
- turns: the input array in its original order, with integer given and requested amounts.
- cases: one output object for each input case, preserving input order.
- receipt_sha256: SHA-256 digest of the canonical report JSON before this digest is appended.

Each case object contains label, case (the exact accepted case object), all_within (true iff no computed ending value violates the declared interval), returns_to_initial (true iff the final value equals the declared initial count), ending_tokens (signed rational string), uncredited_tokens (sum of all given amounts not credited under the declared fraction, rational string), flagged_turns (one-based turn positions with an ending value outside the interval, empty when none), and turns (one result object for each input turn).

Each per-turn object contains turn (one-based position), start and end (signed exact rational strings), credited (nonnegative exact rational string), requested (input integer), and status (within, below-zero, or above-limit). End values are arithmetic prefixes, never clipped; the next start is exactly the previous end. A rational string is an integer when its denominator is one, otherwise numerator/denominator. Bounds are inclusive. A case can return to its initial value even while having flags earlier, and a case can stay within bounds without returning to its initial value.

## Local storage, privacy, backup and compatibility

Use a private writable folder for worksheets and exported ZIPs. The program reads the local schematic worksheet and writes only an explicitly requested fresh export; no credentials, personal identifiers, remote service, telemetry or automatic sharing are involved. Use fictional case labels and avoid placing private data in worksheet files or filenames. Export contains the input bytes verbatim, so a copy also retains any supplied labels and other allowed data. Keep a separate backup of the exact input and generated ZIP, and record the printed archive digest independently; editing whitespace changes the worksheet digest and the reconstructed archive.

The ZIP format uses fixed member order/timestamps and Python's deflate implementation. Exact reconstruction is tested using the same Python runtime and compression implementation; different runtime/compression implementations may produce other ZIP bytes while retaining equivalent file content. For exact verification keep the original ZIP, worksheet, source version and runtime/compression version together; verify those files before switching runtime. The embedded SHA256SUMS checks each of the four report payload members independently. The report and source archive pins are consistency records, not signatures or proof of authorship.
