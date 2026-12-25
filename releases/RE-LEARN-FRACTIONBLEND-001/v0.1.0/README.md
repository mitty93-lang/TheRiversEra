# FractionBlend Cards Studio v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Purpose
Offline elementary fraction-card exercise comparing mean of authored fraction rows with mean of physically imagined paper-card copies. Copy count may be zero, so a row can exist without copies. Exact rational arithmetic. No actual grades, education records, assessment, predictions, target solving, optimization, models, physical operation or private data.

## Quickstart
Python 3.10+ standard library. Fresh extraction, no setup/network.
```sh
python -B studio.py review examples/lesson.json
python -B studio.py build examples/lesson.json lesson.zip
python -B studio.py verify examples/lesson.json lesson.zip
```
Review emits JSON; open worksheet.txt and answer-key.txt separately. Example 1/2 with 3 copies, 1/4 with 1 copy gives repeated sum 7/4, mean per copy 7/16, mean per row 3/8. Both differ. If every copy count is zero, repeated sum is zero but mean per copy and means_equal are null, not zero. Mean per authored row still defined. No actual physical paper handling tested.

## Input and methods
JSON title 1–100 printable chars without outer whitespace, cases list 1–32. Case id unique card-[0-9]{1,2}; rows list 1–5 triples [numerator,denominator,copies], exact integers 0≤numerator≤denominator 1..6, copies 0..4. No bool/float, extra/duplicate fields, actual records. Source bounded16,000 bytes. Pure original w*got/possible term using Fraction, independently checked against copy count times fraction. Sum repeated terms, divide by total copies only when positive; also arithmetic mean of every authored row including zero-copy rows. Report individual terms/zero-copy positions, exact rational totals, per-row and per-copy means and equality or undefined.

## Output and replay
Packet contains source.json exact original, report.json exact results, worksheet.txt literal prompts, answer-key.txt complete answers, manifest.json hashes of four files. Inert text/JSON only. No actual document editing, database, browser, printer, network or external effect. Build refuses occupied path; verify reproduces exact bytes and rejects mismatch. Exit 0 success, 2 invalid source/output/mismatch. Rebuild at fresh destination from original input if needed. No actual human grading or printing.

## Qualification and rights
`python -OB -m unittest -v` four native tests including 18,225 exhaustive two-row fraction/copy arithmetic cases independently expanded by literal repetition, zero-copy controls, malformed input, literal titles, native build/replay, occupied output, altered packet and strict manifest omission/nonregular guards. `python -OB package.py rebuilt.zip` from clean extract reproduces exact source archive. Original source/rights in PROVENANCE.md, upstream LICENSE/NOTICE and canonical grant retained. GradeLens unchanged and not bundled, only generic term arithmetic.
