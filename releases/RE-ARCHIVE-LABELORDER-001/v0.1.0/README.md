# LabelOrder Cards Studio v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Purpose
Offline elementary classroom paper-symbol worksheet. Read an authored key from A/B/C to fixed invented labels red/blue/green, look up each symbol in a short ordered sequence, retain repetitions, and count distinct used symbols separately from distinct used labels. This introduces many-to-one lookup and order preservation. No actual document, EPUB, reading file, link/path, routing, identity, real record, model or operation.

## Quickstart
Python 3.10+ standard library. Fresh extraction, no setup/network.
```sh
python -B studio.py review examples/lesson.json
python -B studio.py build examples/lesson.json lesson.zip
python -B studio.py verify examples/lesson.json lesson.zip
```
Review emits exact JSON; view worksheet.txt and answer-key.txt separately. Example A=red, B=red, C=blue, sequence ABCA → red,red,blue,red. Three distinct symbols, two distinct labels. Red appears three times. Mapping keys not used remain explicitly listed; input mapping may omit a symbol only when that symbol is not in the sequence.

## Input and method
JSON title 1–100 printable chars no outer whitespace; cases list 1–32; unique id card-[0-9]{1,2}; mapping object 1–3 keys among A,B,C and value exactly red,blue,green; sequence uppercase A/B/C 1–8 characters, restricted to declared mapping keys. Unknown labels/symbols, empty sequence, extra/duplicate fields, bool, actual arbitrary strings/paths rejected. Input bounded16,000 bytes. Native pure list append from exact lookup on fresh local list. Report ordered labels including repeats, 1-based positions, counts per declared symbol and all three labels, unused keys, distinct counts and equality flag. No sorting or deduplication of ordered labels.

## Output and replay
Packet contains source.json exact original, report.json literal results, worksheet.txt prompts, answer-key.txt exact results, manifest.json four hashes. Inert text/JSON only. No browser, printer, archive extraction, network, database, external service or actual document operation. Build refuses occupied output; verify reproduces exact bytes and rejects mismatch. Exit 0 success, 2 invalid source/output/mismatch. Rebuild from unchanged source at fresh destination if needed. No actual printing/human assessment.

## Qualification and provenance
`python -OB -m unittest -v` four tests including 2,187 exhaustive invented complete three-key mappings and four-symbol rows, 8,748 independent positional lookup references; incomplete map/unknown checks, malformed input, literal title, native build/replay, occupied output, rehashed altered packet and strict manifest omission/nonregular guards. `python -OB package.py rebuilt.zip` from clean extract reproduces exact source ZIP. See PROVENANCE.md and upstream LICENSE/NOTICE, canonical attribution grant. Historical FolioLinks unchanged; only one pure list lookup expression retained.
