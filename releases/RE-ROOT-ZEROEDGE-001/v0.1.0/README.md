# ZeroEdge Cards Studio v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Purpose
Offline elementary paper-number worksheet about zero at the boundaries of an invented signed row. Make hypothetical copied rows with leading zeros removed, trailing zeros removed, both removed. Preserve original, including interior zeros; count distinct removed positions. All-zero row has leading and trailing counts both equal length, but unique removed count only length. No actual record transformation, identifier normalization, data cleaning, model, polynomial/root solving, operational or physical application.

## Quickstart
Python 3.10+ standard library. Fresh extraction, no setup/network.
```sh
python -B studio.py review examples/lesson.json
python -B studio.py build examples/lesson.json lesson.zip
python -B studio.py verify examples/lesson.json lesson.zip
```
Review emits exact JSON. Open worksheet.txt and answer-key.txt separately. Example [0,2,0,-3,0,0]: left trim [2,0,-3,0,0], right trim [0,2,0,-3], both [2,0,-3]. Unique edge zero positions 1,5,6; retained interior zero original position3. All-zero [0,0,0] gives empty trimmed copies, leading/trailing counts3 each, unique removal3, no first/last nonzero.

## Input and method
JSON title 1–100 printable chars no outer whitespace; cases list1–32; each unique id card-[0-9]{1,2}; values list1–8 exact integers -6..6. No bool/float, actual data, extra/duplicate fields. Input bounded16,000 bytes. Original trim function copies a list and removes initial zero entries; apply separately to original and reversed copy and to the two edges. Direct first/last nonzero index separately checks both-trim result. Report original plus three trimmed copies, leading/trailing and unique edge counts, original 1-based removed and retained zero positions, first/last nonzero null for all-zero. No actual source files changed.

## Output and replay
Packet contains source.json original bytes, report.json exact literal results, worksheet.txt prompts, answer-key.txt complete results, manifest.json hashes. Inert text/JSON only, no browser, printer, database, network or external effect. Build refuses occupied output; verify recreates exact bytes and rejects mismatch. Exit0 success,2 invalid input/output/mismatch. Rebuild fresh from unchanged source if needed. No actual printing/human review tested.

## Qualification and provenance
`python -OB -m unittest -v` four local tests including 19,530 exhaustive invented signed rows length1–6 with independent first/last nonzero index and membership counts, malformed input, literal title, native build/replay, occupied output, altered packet and strict manifest omission/nonregular guards. `python -OB package.py rebuilt.zip` from clean extraction reproduces exact ZIP. See PROVENANCE.md and upstream LICENSE/NOTICE and canonical attribution grant. Historical RootCensus unchanged; only generic list-copy trimming function retained.
