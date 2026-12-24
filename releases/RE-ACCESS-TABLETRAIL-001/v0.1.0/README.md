# TableTrail Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. The Rivers Era, explicit-input accessibility and chart description research.

TableTrail is an offline classroom table exploration application. Use two explicit keyboard actions to traverse an invented dated data table, inspect one cell at a time, retain up to eight marked cells, compare them and deliberately approve an exact reproducible record. Unlike ChartTeller's existing chart summary and revision comparison, TableTrail allows a reader to navigate a single table without a chart graphic or mouse. Unlike ReadingChoice, the reader selects their own source cells rather than responding to authored questions. Values are abstract fictional classroom counts only; no device control or physical operation.

## Installation and complete workflow

Extract into a writable local folder. Python 3.10+ and standard library only. No server, account or internet. Use py -3 if needed.

    python -B tabletrail.py study EXAMPLE.csv EXAMPLE-META.json example-record.json

Press Enter on an empty line to advance the menu. Press one Space followed by Enter to select. Current row/column, exact date, series, value and unit, mark status and menu option appear as a terminal JSON text record on standard error. No keyboard listener outside the application. Next/previous row and series wrap around at the ends. The menu returns to its first option after selecting an action. Mark or unmark retains/removes the current cell; marks are ordered by selection. Review marked cells displays all marks and comparisons without hiding missing values or changing the source. The default review action returns to the table. Advance once and select Approve marked cell record to create a fresh output. Cancel, Quit or EOF closes with no file. Approval requires the exact current marked data to match the review record. A ninth mark is rejected with exit 2; limit the study to eight marks and create another record for further cells. Entire source remains untouched.

The supplied example has three dated rows and three series: Blue paper and Green paper share the unit pieces; Story pages has unit pages. A missing Green paper entry remains missing. Example switch input marks Blue paper on January 1 and January 2, then approves: 2 pieces and 5 pieces, right-minus-left = 3 pieces.

    python -B tabletrail.py study EXAMPLE.csv EXAMPLE-META.json example-record.json < EXAMPLE-SWITCHES.txt
    python -B tabletrail.py verify example-record.json ACTUAL_SHA256

Use the digest printed by study. The included EXAMPLE-RECORD.json is the exact expected record. Verify independently requires the digest and replays the complete explicit keyboard event history against the exact embedded input bytes. Changed values, inconsistent events, or a re-signed altered report reject. A pin is integrity evidence, not identity or a signature.

## Create a classroom table

CSV must have first column date and 1–6 named numeric series. Rows contain unique increasing ISO YYYY-MM-DD dates, maximum 20 rows. Blank cells mean missing; zero is a value. Decimal numbers follow the original ChartTeller parser, magnitude <=10^12 and at most 14 fractional digits. Example:

    date,Paper,Story
    2026-01-01,2,5
    2026-01-02,,6

Metadata JSON:

    {"title":"Fictional example","units":{"Paper":"pieces","Story":"pages"}}

All names/units must be nonempty printable text and units map names exactly. Metadata also accepts the native optional chart_type and expected_step_days fields, which are preserved as source bytes but not used for navigation or comparison. Source files strict UTF-8, each <=64 KiB; duplicate metadata fields, missing metadata units, invalid row width, missing/duplicate/out-of-order dates and unsafe labels reject. No private or sensitive data.

## Comparison semantics

Marks are ordered, unique cell coordinates. Every unordered pair of marked positions is displayed with pair indexes (zero-based), preserving earlier and later marking order. If the unit strings agree and both values exist, the record reports exact later-minus-earlier decimal difference; an internal precision of 60 covers all allowed inputs without rounding. Different units take precedence over missing values when categorizing a pair; there is no conversion. Missing values never become zeros. Same-unit comparison does not imply different series measure equivalent phenomena; the example is toy classroom counting. No derived forecasts, grade, assessment of a person, or recommendation.

The approved canonical JSON includes marked cells, pair comparison values, exact original CSV and metadata bytes in base64, their digests, exact recorded input events, title and author credit. The data can be read offline by any JSON reader. Only a fresh filename is written. Verify reads a regular local record up to 512 KiB, validates SHA-256 and reproduces exact canonical bytes using the complete explicit event history including final approval. The record is not signed or encrypted; keep separately retained trusted pins and store locally.

## Qualification and source lineage

    python -B -m unittest -v
    sha256sum -c SHA256SUMS
    python -OB package.py NEW.zip

Five integrated tests: 3,120 reachable states and 5,200 independent menu transition checks on a 2×2 model; every ordered pair of nine fictional cells (72 comparisons) independently checked with rational arithmetic and missing/units semantics; actual CLI selection, review, approval, replay, altered report and no-overwrite; malformed input and mark bound; optimized packaging omission guard. Existing ChartTeller dataset/decimal formatting and SwitchDraft text safety/canonical/digest helpers are preserved exactly. Historical ChartTeller Revision Review and ReadingChoice packages retain all prior contents and rights. No real accessibility hardware, graphical browser or clinical qualification.

See PROVENANCE.md, NOTICE, LICENSE, LICENSE-SYNTHICSOFT-ATTRIBUTION.
