# EvenStrip Cards Studio v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Purpose
Offline elementary number-card exercise: draw consecutive paper spaces, fill each authored row with its token count, add one blank spacer if the row has odd count. Count occupied paper positions, empty rows, spacer positions and total spaces. No actual files, file layout, audio/media, parser, binary processing, operational systems or real data.

## Quickstart
Python 3.10+ standard library. Fresh source extraction, no setup/network.
```sh
python -B studio.py review examples/lesson.json
python -B studio.py build examples/lesson.json lesson.zip
python -B studio.py verify examples/lesson.json lesson.zip
```
Review emits exact JSON. Open worksheet.txt and answer-key.txt separately. Example [3,0,2,1]: first row tokens 1–3, spacer4; second empty has no positions; third tokens5–6; fourth token7 spacer8. Total6 tokens,2 spacers,8 spaces. All-zero rows produce zero spaces, no spacers; zero counts are even, so all_rows_even is true.

## Input and method
JSON title 1–100 printable characters no outer whitespace, cases list1–32. Each unique id card-[0-9]{1,2}; counts list of 1–8 exact integers 0..8. No bool/float, actual data, duplicate/extra fields. Source bounded16,000 bytes. Pure original count expression previous_spaces+row_count+(row_count%2), with previous count starting at zero. For nonempty row, numbered first and last occupied slots from1; empty row gets null positions. Spacer if odd count, else null. Report row slots before/after, token positions, spacer counts/positions, empty row flags and final count identity.

## Output and replay
Packet contains source.json exact original, report.json integer results, worksheet.txt literal prompts, answer-key.txt exact results, manifest.json four hashes. Inert plain text/JSON only. No printer, browser, database, network, actual documents, audio/file processing or external effect. Build refuses occupied output; verify reconstructs exact bytes and rejects mismatches. Exit 0 success, 2 invalid input/output/mismatch. Rebuild new path from unchanged source if needed. No actual printing/human assessment.

## Qualification and provenance
`python -OB -m unittest -v` four tests including 6,561 exhaustive toy four-row sequences and 26,244 row-position checks independently assembled as literal paper-strip label lists, empty and odd/even cases, malformed input, literal title, native build/replay, occupied output, altered packet and strict manifest omission/nonregular guards. `python -OB package.py rebuilt.zip` from clean extract reproduces source ZIP. Original source/rights in PROVENANCE.md, upstream LICENSE/NOTICE and canonical attribution grant. Historical PCMLedger unchanged; only one pure numeric count expression included.
