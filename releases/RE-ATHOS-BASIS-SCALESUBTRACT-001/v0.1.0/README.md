# ATHOS ScaleSubtract Cards v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Purpose
Offline invented arithmetic lesson for two equal-length signed paper-number rows and a single authored signed multiplier. Multiply each right-hand number, subtract products from matching left-hand numbers, then add products back to recover the left row. Distinguish unchanged slots from zero result slots; verify total identity. No solving equations, fitting, basis construction, applied linear algebra, models, optimization, actual records or operations.

## Quickstart
Python 3.10+ standard library. Fresh source extraction, no setup/network.
```sh
python -B studio.py review examples/lesson.json
python -B studio.py build examples/lesson.json lesson.zip
python -B studio.py verify examples/lesson.json lesson.zip
```
Review emits exact JSON. Open worksheet.txt and answer-key.txt separately from packet. Example left [1,2,-3], right [-1,0,2], multiplier 2 → products [-2,0,4], result [3,2,-7], recovered [1,2,-3]; unchanged position 2. A zero multiplier leaves every slot unchanged. An entirely zero resulting row can occur with nonzero multiplier if products equal left values.

## Input/method
JSON title 1–100 printable chars no outer whitespace; cases list 1–32. Each case unique id card-[0-9]{1,2}; left/right equally long lists of 1–6 integers -6..6, multiplier integer -3..3. No booleans, floats, actual records, duplicate/extra fields. Source bounded16,000 bytes. Exact integer products, original single arithmetic assignment subtracts product in a fresh local list, independent addition recovery and total identity checked. Report original rows, products, result, recovered left, all totals, unchanged positions, zero result positions, zero multiplier and all-result-zero flags. No actual data changes.

## Output/replay
Packet contains original exact source.json, report.json, worksheet.txt literal prompts, answer-key.txt complete results, manifest.json four hashes. Inert text/JSON, no database, printer, browser, network or external effect. Build refuses occupied path, verify reproduces exact bytes and rejects mismatch. Exit 0 success, 2 invalid source/output/mismatch. Rebuild fresh with unchanged original if needed. No actual printing/human assessment tested.

## Qualification and provenance
`python -OB -m unittest -v` four local tests including 109,375 independently repeated-addition toy row pairs/multipliers and 328,125 slot witnesses, malformed input, literal title, native build/replay, occupied output, altered packet and strict manifest nonregular/omission checks. `python -OB package.py rebuilt.zip` from fresh extraction reproduces source archive. Exact source and rights recorded in PROVENANCE.md, upstream LICENSE/NOTICE and canonical attribution grant retained. Historical original unchanged; only one pure arithmetic assignment included.
