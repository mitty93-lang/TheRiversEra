# TextTable Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. The Rivers Era, archival and data exchange education programme.

Create a real local text-only CSV exchange packet from invented classroom table cells while preserving commas, quote marks, Unicode, blank entries and multiline descriptions. The complete output contains exact original lesson, portable CSV, logical-row structural evidence and a digest manifest. A verified export command writes a fresh CSV only after exact packet replay. This is a useful authoring and exchange workflow, distinct from RowDocket's existing structural inventory of a supplied CSV, ChartTeller's dated chart descriptions and TableTrail's read-only user selections. No real student records, private data, spreadsheet formulas, active content, external transfer or operation of any outside service.

## Installation and workflow

Extract the source ZIP into a writable folder. Python 3.10+ standard library only. No network or account.

    python -B texttable.py build EXAMPLE.json classroom.zip
    python -B texttable.py verify EXAMPLE.json classroom.zip ACTUAL_SHA256
    python -B texttable.py export-csv EXAMPLE.json classroom.zip ACTUAL_SHA256 classroom.csv

Use the digest printed by build. Open classroom.csv in a plain text editor or standards-aware CSV importer. The example packet EXAMPLE-PACKET.zip has SHA-256 9cd52613476b5788148664abdb8ac8a73bf4b134d4f8d2154312cd4ea5d81d5e. You can also extract the generated ZIP yourself; the verified export command writes only the known expected CSV after source and packet exact replay. Previous output remains unchanged; use fresh filenames.

Example table has a header Item, Description, Note and three fictional rows. The comma in “red, green” remains one field. Literal quotes around a word survive doubling in CSV. The multiline note has a physical line break within one logical record. One empty cell remains empty, and the string 001 remains the three characters zero-zero-one. The report counts three data rows, one empty cell and one multiline cell, and maps every logical record, including header, to its physical line span. A spreadsheet application can apply its own type inference and change how leading zeros/dates are displayed or stored; use explicit text-column import or a text editor for exact text fidelity. This product proves the CSV bytes and parsed text cells, not third-party spreadsheet behavior.

## Author a worksheet

    {"schema":"rivers.texttable.lesson.v1","title":"Toy table","columns":["Item","Note"],"rows":[["Paper leaf","red, green"],["Paper book","Line one\nLine two"],["Paper cloud",""]]}

Save as toy.json. Run build toy.json toy.zip. Root fields exactly schema,title,columns,rows. Schema rivers.texttable.lesson.v1. Title trimmed nonempty string <=120 code points without line breaks. Columns list 1–8 distinct case-insensitive headings trimmed nonempty <=60 code points without line breaks. Rows list 1–30, each with exactly the number of columns. Every cell is a string <=500 code points; empty strings allowed. Text is literal, not a number, date or formula type. CR, LF and CRLF are permitted within data cells and preserved exactly; other Unicode control/format or unassigned categories are rejected. Text whose Unicode NFKC-normalized leading view after whitespace begins with =, +, - or @ (including full-width compatibility forms) is intentionally outside this classroom profile to avoid authoring formula-like cell content; no spreadsheet program is run. The exclusion uses NFKC only for validation; permitted raw text is retained byte-for-byte in CSV and source. The rejection is conservative, not a general malicious-content detector. UTF-8 source <=64 KiB; duplicate fields, malformed JSON or ragged rows reject. Only invented classroom records.

## CSV encoding and integrity

Every field is quoted, literal double quotes doubled, records joined by CRLF with final CRLF. UTF-8 with no BOM. This preserves empty fields, Unicode and original newline sequences inside quoted cells. The retained RowDocket native scanner independently validates exact byte fingerprint, field widths and logical-record start/end lines. The standard library CSV reader then independently re-parses the actual bytes and compares every cell (including header) with the exact source strings. Only a fully matching result is emitted.

The packet contains lesson.json (exact source bytes), table.csv (portable text CSV), report.json (title, digests, header/data/column counts, empty/multiline totals, exact roundtrip flag, native line spans and author attribution; no data cell contents copied into report) and manifest.json (digests of the three payloads). Canonical JSON and fixed ZIP timestamps produce deterministic local bytes with the same compression runtime. The source CSV and lesson necessarily carry their supplied text; never use private records.

Build requires fresh .zip filename. verify checks the trusted SHA-256 pin of the supplied packet against a deterministic full rebuild from original lesson and compares exact bytes. Even an altered/re-pinned packet fails. export-csv requires this same verification before exclusively writing a fresh .csv file. It does not extract arbitrary ZIP contents. A digest is an integrity reference, not a signature. Exit 0 complete; exit 2 invalid source, file or replay failure. No external sends or spreadsheet automation.

## Qualification and rights

    python -B -m unittest -v
    (cd upstream && python -B -m unittest -v)
    sha256sum -c SHA256SUMS
    python -OB package.py NEW.zip

Six integrated and three unchanged original tests. Independent standard CSV writer/reader and literal CR/LF/CRLF physical-line oracle compare 1,000 synthetic combinations covering Unicode, leading zeros, blanks, spaces, comma, quote and multiline forms. Exact example packet and digest, malformed input and formula-like rejection, real CLI verified export, no overwrite, altered/re-pinned packet refusal and optimized mandatory-entry omission guard. Complete original RowDocket source retrieved, hashed, and rebuilt identical to canonical published archive. No real records, external tool compatibility certification or privacy compliance claim.

See PROVENANCE.md, NOTICE, MIT LICENSE and canonical LICENSE-SYNTHICSOFT-ATTRIBUTION.
