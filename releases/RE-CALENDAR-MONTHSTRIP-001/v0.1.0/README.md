# MonthStrip Cards Studio v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Purpose
Offline classroom arithmetic using three invented paper strips, each made of twelve numbered groups. The names equal30, second28 and second29 describe fixed length conventions. Learners check if an authored group/slot exists, then count its 1-based ordinal from strip start and remaining slots. The patterns happen to have familiar month-sized counts but this is not a calendar/date converter, climate model, scheduling, actual data or operational application.

## Quickstart
Python 3.10+ standard library. Fresh source extraction, no network/setup.
```sh
python -B studio.py review examples/lesson.json
python -B studio.py build examples/lesson.json lesson.zip
python -B studio.py verify examples/lesson.json lesson.zip
```
Review emits exact JSON. Open worksheet.txt and answer-key.txt separately. Example group 2 slot 29: equal30 ordinal 59; second28 invalid (null); second29 ordinal 60. Group 3 slot 1 gives 61,60,61. Group 4 slot 31 invalid in all; group 1 slot 1 ordinal one in all. A slot can be valid in some patterns and invalid in others.

## Input/method
JSON title 1–100 printable chars without outer whitespace; cases list 1–32. Every unique id card-[0-9]{1,2}; group integer1..12, slot integer1..31. Bool/float/actual dates/records, extra or duplicate fields rejected. Source bounded16,000 bytes. Exact native prefix sum from all preceding groups plus slot for valid position; remaining slots after valid position = strip total minus ordinal. Pattern lengths: equal30 all thirty; second28 [31,28,31,30,31,30,31,31,30,31,30,31]; second29 same but second group29. Total 360,365,366. Invalid slot has null ordinal and remaining; valid-only spread null when no valid pattern, zero if one valid; same_ordinal_all true only when all three valid and equal. No actual data, time, calendar year or interpretation.

## Output/replay
Packet includes source.json exact original, report.json (group lengths, prefix, validity, positions, remaining, comparisons), worksheet.txt (literal prompts and strips), answer-key.txt exact results, manifest.json four hashes. Inert text/JSON only; no actual page, printer, browser, database, network or external effect. Build refuses occupied path; verify reproduces exact bytes and rejects mismatch. Exit 0 success, 2 malformed input/output/mismatch. Rebuild at fresh destination from original if needed. No actual printing/human assessment.

## Qualification and provenance
`python -OB -m unittest -v` four local tests with all 372 group/slot pairs (1,116 pattern positions) independently enumerated by explicit paper labels, all-valid/none-valid boundaries, malformed input, literal title, actual build/replay, occupied output, altered packet and strict manifest nonregular/omission checks. `python -OB package.py rebuilt.zip` from clean extraction reproduces exact ZIP. See PROVENANCE.md and upstream LICENSE/NOTICE, canonical attribution grant. Original ModelCalendarAudit unchanged and not bundled, only pure prefix sum and one tuple.
