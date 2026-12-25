# ATHOS GapRatio Cards v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Purpose
Offline classroom arithmetic for three invented signed number cards: target, left and right. Subtract target from each value, take absolute magnitudes, compute exact right-over-left ratio where defined, and distinguish equal values from equal absolute gaps. This is basic signed subtraction, magnitude and fraction division, not a numerical convergence, optimization, estimation, measurement or performance tool.

## Install and quickstart
Python 3.10+ standard library only. Extract in a fresh directory, no setup or network.
```sh
python -B studio.py review examples/lesson.json
python -B studio.py build examples/lesson.json lesson.zip
python -B studio.py verify examples/lesson.json lesson.zip
```
Review gives exact JSON. Build creates worksheet and answer key, view each in a plain text editor. Example target 2, left -1, right 5: signed gaps -3 and +3, magnitudes 3 and 3, ratio 1; equal gap but different values. Both zero returns null (undefined), as does left zero and right nonzero, but right zero with nonzero left returns exact 0.

## Input contract and output
JSON object title (1–100 printable characters without outer whitespace), cases array 1–32. Each unique id matches card-[0-9]{1,2}, target, left, right are exact integers -12..12. No booleans/floats, extra or duplicate keys, actual data or text values. Input bounded 16,000 bytes. Signed gaps value minus target; absolute gaps nonnegative. Exact Fraction computation using parent pure quotient expression, never dividing by zero. Explicit ratio_defined flag and gap_case both_zero/left_zero_only/right_zero_only/both_nonzero. No comparison of performance or suggested corrections.

## Persistence and recovery
Packet includes source.json (original exact bytes), report.json (exact quantities), worksheet.txt (questions), answer-key.txt (literal answers), manifest.json (hashes of four files). All inert plain text/JSON, no generated executable or spreadsheet. No database, browser, printer, service or external effects. Build refuses existing destinations; verify reconstructs exact bytes from original source and rejects mismatches. Exit 0 success, 2 invalid input/output or mismatch. Rebuild at a new destination only if needed. No actual printing or human review tested.

## Qualification and provenance
`python -OB -m unittest -v` runs four native tests, including 15,625 independently calculated toy triples, exact zero-denominator branches, malformed input, literal title, native CLI replay, occupied output, rehashed altered packet and strict manifest omission/nonregular checks. `python -OB package.py rebuilt.zip` reproduces source ZIP from fresh extraction. See PROVENANCE.md and original upstream LICENSE/NOTICE, canonical grant for new work. RefineOrder original unchanged and not distributed in this product; only one safe elementary arithmetic line retained.
