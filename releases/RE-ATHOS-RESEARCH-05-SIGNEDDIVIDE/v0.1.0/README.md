# ATHOS SignedDivide Cards v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Purpose
Offline elementary arithmetic practice for invented signed fractions. Split the same fraction into the integer at or below it (floor) plus a nonnegative fractional remainder, and the integer toward zero plus a signed fractional remainder. Learn why negative nonintegral inputs differ. No actual data, radix expansion, modular equations, cryptography, allocation, optimization or operational use.

## Quickstart
Python 3.10+ standard library. Fresh source extract, no setup or network.
```sh
python -B studio.py review examples/lesson.json
python -B studio.py build examples/lesson.json lesson.zip
python -B studio.py verify examples/lesson.json lesson.zip
```
Review emits exact JSON; open worksheet.txt and answer-key.txt separately from packet. Example -7/3 = -3 + 2/3 (floor) = -2 - 1/3 (toward zero). For +7/3 both have whole 2, remainder 1; for -6/3 both whole -2, remainder 0. Zero has both whole and remainder zero.

## Input contract and method
JSON title (1–100 printable characters without outer whitespace), cases list 1–32. Each case unique id card-[0-9]{1,2}, numerator signed integer -48..48, denominator positive integer 1..12. No extra fields, duplicate keys, bool, float, strings as numbers, actual data or zero denominator. Source bounded16,000 bytes. Native pure divmod assignment gives floor whole q/remainder r; applying to magnitude and restoring sign gives toward-zero pair. Both integer reconstruction identities checked, exact fractions via Fraction with positive denominator. Output whole_parts_equal and exact_integer separately.

## Outputs
Packet source.json exact original, report.json (fraction and two decompositions), worksheet.txt, answer-key.txt, manifest.json (four literal hashes). Inert JSON/plain text only. No database, browser, printer, network or external action. Build requires a new destination and refuses existing path; verify reproduces exact bytes and rejects differences. Exit 0 success, 2 invalid source/output/mismatch. Rebuild at fresh destination from original unchanged input if needed.

## Qualification and provenance
`python -OB -m unittest -v` runs four native tests, 1,164 exhaustive authored fractions each checked against independently enumerated rational integer bounds and both reconstruction identities, plus malformed input, literal title, native build/replay, occupied output, rehashed altered packet and strict manifest omission/nonregular guards. `python -OB package.py rebuilt.zip` from fresh extract reproduces exact source archive. No actual printing/human assessment tested. Exact rights and source in PROVENANCE.md and upstream LICENSE/NOTICE, canonical attribution grant retained. Original RadixWork remains unchanged and only one pure division line included.
