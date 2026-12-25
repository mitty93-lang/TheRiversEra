# ATHOS PartLength Studio v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

Offline classroom mathematics: compare the exact counts of unordered sums by the number of summands. An authored list of positive integer sizes is used in both repeated-size and distinct-size modes. Unlike Ferrers' shape and hook exercises, BlockProfile's labeled object groups, and SumTiles' ordered tuples, this study counts each unordered integer multiplicity vector once. Use the plain-text worksheet before distributing the separate answer key.

## Quick start
Requires Python 3.9+ standard library. In this extracted folder:
```
python -B partlength.py build EXAMPLE.json my-lesson.zip
python -B partlength.py verify EXAMPLE.json my-lesson.zip <printed-sha256>
```
Build requires a fresh local ZIP path. Verify compares every exact byte to the deterministic rebuild, plus supplied SHA-256. Same Python/ZIP implementation recommended for archival byte-replay. Existing output is never overwritten.

## Inputs
UTF-8 JSON up to 64 KiB. All fields required, no extras or duplicate fields. Schema `athos.partlength.lesson.v1`; title printable 1–120 characters; cases list with 1–32 objects. Each has unique lowercase ASCII id (1–32 letters/digits/hyphens, starts with letter), integer total 0–40, and 1–8 unique integer part sizes 1–40. Booleans are not integers. Example:
```json
{"schema":"athos.partlength.lesson.v1","title":"Invented cards","cases":[{"id":"six","total":6,"parts":[1,2,3]}]}
```
Zero is the empty sum; total zero always has one length-zero decomposition. An impossible positive sum has all-zero counts and empty length bounds.

## Reports and method
Archive contains exact source lesson.json, report.json, worksheet.txt, answer-key.txt, and manifest.json of all four payload SHA-256 digests. Worksheets and answers are literal text (not markup). The report includes schema, title, creator credit, input SHA-256 and case rows. Each row lists id, total, sorted allowed parts and two mode records. A mode record gives mode, counts_by_length (element k counts exactly k summands), count (sum of all entries, verified against the exact upstream program) and nonzero_lengths (first and last occupied lengths, or empty). For total six with sizes 1,2,3 repeated counts are [0,0,1,2,2,1,1], total seven; distinct counts [0,0,0,1,0,0,0], total one. Count recurrence starts at (0,0)=1 and processes each allowed size with ascending total for repeated or descending total for distinct. Independent Cartesian-product multiplicities checked every result in 228 invented reference cases.

No network, real records, chance events, operational use or applied optimization. Keep the original lesson and packet together for verification; failed replay means that source/pin/archive differ and leaves files unchanged. Inputs and packets must be regular local files; symlinks rejected. Shared 8 MiB output/replay bound is checked before writing. Exit 0 success; exit 2 invalid or mismatched input.

## Qualification and lineage
Run `python -B -m unittest -v test_partlength`, then `cd upstream && python -B -m unittest -v test_partitionwitness`. Original archive and its 12 members retained unchanged. Original native total counts run for each mode; original MIT notice accompanies exact canonical Synthicsoft attribution text. See PROVENANCE and TEST-RESULTS. Original source unchanged, new Studio educational presentation additive.
