# CountSquare Cards Studio v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Purpose
Offline elementary algebra on an invented signed number-card row. Compare sum of squares with square of sum; use a frequency table to compute sum of squares, list each different position-pair product once, and verify the elementary expansion identity. No statistics, diversity index, ecological data, sampling, model, optimization or actual records.

## Quickstart
Python 3.10+ standard library. Fresh extraction, no setup/network.
```sh
python -B studio.py review examples/lesson.json
python -B studio.py build examples/lesson.json lesson.zip
python -B studio.py verify examples/lesson.json lesson.zip
```
Review emits exact JSON; open worksheet.txt and answer-key.txt separately. Example [1,-2,3] sum 2, sum squares 14, square of sum4. Pair products -2,3,-6 sum -5, so 14+2×(-5)=4. For [0,3,0], both squared totals equal9 despite a nonzero value; [0,0] has both totals zero. A singleton has no cross terms.

## Input/method
JSON title 1–100 printable chars no outer whitespace, cases list1–32. Each case unique id card-[0-9]{1,2}; values nonempty list1–8 exact integers -6..6. No bool/float, actual data, extra/duplicate fields. Input bounded16,000 bytes. Build occurrence counts including zero and signed values. Original pure sum of squared contributions used on frequency table. Independently compare direct sum of squares and check expansion identity with all pair products i<j. Pairs labeled by original 1-based positions; equal values at different positions still counted separately. Report exact integer totals, frequency rows, pair products and equality flags. No calculation of actual ecological diversity.

## Outputs and replay
Packet source.json original exact bytes, report.json integer quantities, worksheet.txt literal prompts, answer-key.txt complete results, manifest.json four member hashes. Inert plain text/JSON, no database, browser, printer, network or external effect. Build refuses occupied output; verify reconstructs exact bytes and rejects mismatch. Exit 0 success, 2 invalid source/output/mismatch. Rebuild at fresh destination from unchanged source if needed. No actual printing/human assessment.

## Qualification and provenance
`python -OB -m unittest -v` four native tests, 3,905 exhaustive signed toy rows length1–5, independent repeated-addition square and cross-product references, singleton/zero and signed cancellation, malformed input, literal title, native build/replay, occupied output, altered packet and strict manifest omission/nonregular guards. `python -OB package.py rebuilt.zip` from fresh extraction reproduces source bytes. See PROVENANCE.md, upstream LICENSE/NOTICE, canonical attribution grant. Historical EcoCount unchanged; only one generic arithmetic assignment retained.
