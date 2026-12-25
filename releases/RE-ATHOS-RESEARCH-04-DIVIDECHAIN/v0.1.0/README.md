# ATHOS DivideChain Cards v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Purpose
Offline elementary classroom worksheet on dividing each signed number in an invented row by two nonzero authored signed divisors. Compare sequential division with division by their product, reverse the divisor order, and multiply back to restore each original value. Exact fractions, no matrix, pivot selection, solver, applied operations, model, optimization or actual records.

## Quickstart
Python 3.10+ standard library. Fresh extraction; no setup/network.
```sh
python -B studio.py review examples/lesson.json
python -B studio.py build examples/lesson.json lesson.zip
python -B studio.py verify examples/lesson.json lesson.zip
```
Review emits exact JSON; open worksheet.txt and answer-key.txt separately. Example [2,5,-1] divide by -2 gives [-1,-5/2,1/2], then by 3 gives [-1/3,-5/6,1/6], same as division by -6 or divide by 3 then -2. Multiply by -6 to recover [2,5,-1]. Two -1 divisors restore any row unchanged; an all-zero row stays zero for any valid divisors.

## Input and method
JSON title 1–100 printable chars no outer whitespace, cases list 1–32; each unique id card-[0-9]{1,2}, values list 1–6 exact integers -12..12, first_divisor and second_divisor nonzero exact integers -6..6. No bool, float, extra/duplicate fields or zero divisor, actual records. Source bounded16,000 bytes. Fraction conversion and original pure list division expression, direct product, reversed order and multiply-back checked exactly. Report first row, chained, direct, reverse order, restored original, exact totals, product sign and unchanged-row flag. No actual input files altered.

## Output/replay
Packet includes source.json original bytes, report.json exact rational strings, worksheet.txt prompts, answer-key.txt complete results, manifest.json four hashes. Inert text/JSON only, no spreadsheet, device, database, printer, browser, network or external effects. Build refuses occupied paths; verify reproduces exact bytes and rejects differences. Exit 0 success, 2 invalid source/output/mismatch. Rebuild at fresh destination from unchanged source if needed. No actual printing/human assessment.

## Qualification and provenance
`python -OB -m unittest -v` four local tests including 18,000 exhaustive three-card/divisor pairs with directly constructed Fraction witnesses and exact reconstruction totals, malformed input, literal title, native build/replay, occupied output, altered packet and strict manifest omission/nonregular guards. `python -OB package.py rebuilt.zip` from clean extraction reproduces exact source archive. Original source and rights in PROVENANCE.md; upstream LICENSE/NOTICE and canonical attribution grant retained. Prior MatrixRelations unchanged and not bundled; only a single generic division expression included.
