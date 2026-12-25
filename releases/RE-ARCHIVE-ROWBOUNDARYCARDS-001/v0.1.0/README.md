# RowBoundary Cards Studio v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

Offline fictional classroom study of how a logical CSV record can occupy multiple physical lines. Compare minimally quoted and fully quoted representations of the same invented rectangular text cards. Learner-facing literal displays contain JSON string escaping, not a spreadsheet file, so quotes and line break markers remain explicit. Count records and fields, and predict each inclusive physical-line range. The separate answer key contains the original native RowDocket analysis. Unlike TextTable's actual CSV authoring/export, this package performs no spreadsheet export; its product is a paired notation and boundary-reading worksheet.

## Start
Python 3.9+ standard library, no network. Extract the distribution, run:
```
python -B rowboundarycards.py build EXAMPLE.json lesson.zip
python -B rowboundarycards.py verify EXAMPLE.json lesson.zip <printed-sha256>
```
Use a fresh .zip output name. Verify replays exact packet bytes from the supplied original lesson and validates its expected SHA-256. Exact same Python/ZIP implementation is recommended for archival replay. No overwrite and no extraction by the CLI.

## Input
UTF-8 JSON up to 64 KiB. Exact schema rivers.rowboundarycards.lesson.v1, printable title 1–120 characters, 1–16 cases. Each case has a unique lowercase ASCII id 1–32 characters (letter then letters/digits/hyphens), 1–12 rectangular rows of 1–8 fictional string cells each, and final_crlf boolean. Cells up to 96 characters; embedded CRLF pairs allowed, standalone CR/LF and C0 controls/DEL prohibited, first cell BOM excluded. Any Unicode not representable as UTF-8 is rejected. No extra or duplicate fields.
```json
{"schema":"rivers.rowboundarycards.lesson.v1","title":"Invented lesson","cases":[{"id":"cloud","rows":[["cloud","tiny, comma"],["star","two\r\nlines"]],"final_crlf":true}]}
```

## Results
Packet entries: exact lesson.json; report.json; worksheet.txt; answer-key.txt; manifest.json (all four payload hashes). Plain-text learner and instructor editions intentionally separate. Report schema rivers.rowboundarycards.report.v1; title, attribution, source SHA-256, cases. Each case has id, final_crlf and encodings (minimal and all). An encoding has style, literal_json_string (a JSON-escaped depiction of the represented CSV text), and native record audit. Native audit gives SHA-256 of represented UTF-8 bytes, record count, fields_per_record, spans (record number, inclusive start_line, end_line). For sample cloud, two records and two fields; physical spans 1–1 and 2–3 in each representation. JSON escapes depict quote and newline characters without creating live CSV files. No actual student or archive data, formula execution, data import, access-control or conformance claims.

Input guards reject malformed or oversized lessons; regular local files only, no symlink input/verification file. Common 8 MiB packet ceiling before output creation. Exit 0 success, 2 invalid or replay mismatch. Keep original input plus output and printed pin together; changed inputs fail old packet verification.

## Native qualification and rights
Run `python -B -m unittest -v test_rowboundarycards` and `cd upstream && python -B -m unittest -v test_rowdocket`. Independent direct quoting and line-count calculations verify 256 two-row combinations: embedded punctuation/CRLF, empty and Unicode values, final CRLF and both quoting styles. Exact original archive and twelve original members preserved; MIT and canonical Synthicsoft attribution terms included. See PROVENANCE and TEST-RESULTS.
