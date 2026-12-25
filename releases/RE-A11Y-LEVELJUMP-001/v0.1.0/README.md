# LevelJump Cards Studio v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Purpose
Offline elementary classroom lesson about ordered paper cards numbered 1–6. Classify every adjacent step as up one, up jump (at least two), same or down, and enumerate the integers omitted between endpoints of each upward jump. Distinguish repeated omission occurrences from distinct omitted numbers and net change from number of jumps. No HTML, actual headings, document editing, accessibility conformance, sequence repair, real records or optimization.

## Quickstart
Python 3.10+ standard library only. Fresh extraction, no setup/network.
```sh
python -B studio.py review examples/lesson.json
python -B studio.py build examples/lesson.json lesson.zip
python -B studio.py verify examples/lesson.json lesson.zip
```
Review emits exact JSON. Build packet, open worksheet.txt and answer-key.txt separately. Sequence [1,4,1,4,4] has two jumps omitting 2 and 3 each time, one down and one same; four omission occurrences, two distinct omitted numbers, net change +3. Single card has no transitions and net change zero. Down jumps do not contribute to upward omission counts by definition.

## Input and methods
JSON title 1–100 printable chars no outer whitespace; cases list 1–32; unique id matching card-[0-9]{1,2}, values is list of 1–10 exact integers 1..6. No extra fields, duplicate keys, bool/float/actual document values or real records. Input bounded16,000 bytes. Native original pure comparison n>previous+1 determines upward jump. Independent signed difference checks, enumerate only intermediate integers on upward jumps, preserve authored order and repeated values. Transition records include 1-based endpoint positions, values, signed difference, type, omitted numbers. Report totals and distinct values and net change.

## Output and persistence
Packet source.json exact original, report.json exact arithmetic, worksheet.txt literal prompts, answer-key.txt complete results, manifest.json hashes. All inert plain text or JSON, no actual page, browser, printer, service, database or external effect. Build refuses occupied output; verify reconstructs exact bytes and rejects mismatch. Exit 0 success, 2 invalid input/output/mismatch. Rebuild at new output from original unchanged source if needed. No actual printing or human review.

## Qualification and provenance
`python -OB -m unittest -v` four native tests including 7,776 complete five-card sequences and 31,104 direct adjacent-step references, repeated omissions, singleton, malformed input, literal title, native build/replay, occupied output, rehashed altered packet and strict regular manifest omission/nonregular guards. `python -OB package.py rebuilt.zip` reproduces exact source archive. See PROVENANCE.md for exact source and original rights; upstream/LICENSE/NOTICE and canonical attribution grant retained. Original work remains intact; only one pure comparison included.
