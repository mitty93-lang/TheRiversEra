# ATHOS DiffStep Cards v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Purpose
Offline elementary signed subtraction practice on an invented ordered row of number cards. Compute adjacent first differences, second differences of the first row, then reconstruct the original and first differences using their first values and increments. Distinguish no differences from a nonempty all-zero difference row. No sequence extrapolation, polynomial interpolation, prediction, fitting, models, physical math, optimization or actual data.

## Quickstart
Python 3.10+ standard library. Fresh source extract, no setup/network.
```sh
python -B studio.py review examples/lesson.json
python -B studio.py build examples/lesson.json lesson.zip
python -B studio.py verify examples/lesson.json lesson.zip
```
Review shows JSON. Open worksheet.txt and answer-key.txt separately. Example [0,2,5,9] yields first differences [2,3,4], second [1,1], sum of first9 = last minus first. Recovered first row begins 2 and adds 1,1; recovered original starts0 and adds2,3,4. Singleton [-3] yields no differences and all-zero flags null (undefined). Constant [2,2,2] yields first [0,0], second [0], both nonempty and all-zero.

## Input/method
JSON title 1–100 printable chars no outer whitespace, cases list1–32. Each unique id card-[0-9]{1,2}; values nonempty list1–8 exact integers -9..9. Reject bool/float, actual data, extra/duplicate fields. Source bounded16,000 bytes. Historical pure subtraction expression invoked only at valid adjacent indices; second row made from first, no higher-order computation, no inference about future values. Independently check restoration and endpoint sum identity. Report rows, restores, total/end difference, empty flags, all-zero flags null when empty and 1-based nonzero positions.

## Output/replay
Packet source.json exact original, report.json integer results, worksheet.txt literal prompts, answer-key.txt complete results, manifest.json four hashes. Inert text/JSON only. No printer, browser, database, real data, network or external effect. Build refuses occupied path; verify reconstructs exact bytes and rejects mismatch. Exit 0 success, 2 invalid source/output/mismatch. Rebuild at fresh output using unchanged source if needed. No actual printing/human assessment.

## Qualification and provenance
`python -OB -m unittest -v` four native tests, 19,530 exhaustive toy rows across lengths1–6 with independently expanded second difference formulas and restoration/endpoint tests, empty and zero controls, malformed input, literal title, native build/replay, occupied output, altered packet and strict manifest omission/nonregular checks. `python -OB package.py rebuilt.zip` from clean extract reproduces exact source archive. Original source and rights in PROVENANCE.md, upstream LICENSE/NOTICE and canonical attribution grant; historical NewtonWitness unchanged and only one pure subtraction expression retained.
