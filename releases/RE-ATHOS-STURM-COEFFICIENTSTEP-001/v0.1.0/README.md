# ATHOS CoefficientStep Cards v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Purpose
Offline elementary abstract symbolic algebra exercise for invented polynomial coefficient cards. Starting with coefficients ordered constant first, multiply each nonconstant coefficient by its slot index and lower its power by one. Repeat to obtain first and second formal derivative coefficient rows; report actual degree versus declared slot count and distinguish zero polynomial. No values substituted, root solving, physical calculus, differential model, fitting, optimization or actual data.

## Quickstart
Python 3.10+ standard library. Fresh source extraction, no network/setup.
```sh
python -B studio.py review examples/lesson.json
python -B studio.py build examples/lesson.json lesson.zip
python -B studio.py verify examples/lesson.json lesson.zip
```
Review emits exact JSON; open worksheet.txt and answer-key.txt separately from packet. Example [1,2,-3,4] represents 1+2t−3t²+4t³; first row [2,-6,12], second [-6,24]. Constant [5] produces [0] for first and second; both zero have undefined actual degree (null). For [0,-2,0,0] declared highest slot 3 but actual degree 1, first [-2,0,0], second [0,0]. Trailing zero slots remain as authored after step; [0] represents zero when no slots remain.

## Input and method
JSON title 1–100 printable chars no outer whitespace, cases array 1–32. Every unique id card-[0-9]{1,2}; coefficients list 1–7 exact integers -6..6. No bool/float, actual data, duplicate/extra keys. Source bounded16,000 bytes. The original pure list expression multiplies coefficient by its power, drops the constant, preserving remaining slots. Independently check first and second coefficient identities using index formulas. Report original and first/second coefficient rows, declared highest slot, actual degree (null for zero), flags and per-first-term mapping. No actual numeric root evaluation.

## Output and replay
Packet contains source.json original bytes, report.json exact integer coefficients, worksheet.txt literal prompts, answer-key.txt complete answers, manifest.json four hashes. Plain inert text/JSON; no actual grades, printer, browser, database, model, network or external effect. Build refuses occupied path; verify reproduces exact bytes and rejects mismatch. Exit 0 success, 2 invalid input/output/mismatch. Rebuild at new destination with unchanged original if needed. No actual printing/human assessment.

## Qualification and provenance
`python -OB -m unittest -v` four local tests, 19,530 exhaustive invented coefficient vectors across lengths 1–6 with independently constructed repeated-addition witnesses and actual degree checks, constant/zero/trailing zeros, malformed input, literal title, native build/replay, occupied output, altered packet and strict manifest omission/nonregular guards. `python -OB package.py rebuilt.zip` in clean extraction reproduces exact source archive. See PROVENANCE.md, upstream LICENSE/NOTICE and canonical attribution grant. Historical RootWitness unchanged; only one elementary coefficient expression included.
