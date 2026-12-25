# ATHOS AdjacentMean Cards v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Purpose
Offline classroom exact arithmetic on a row of invented signed paper numbers. Form each overlapping adjacent-pair mean once, compare reversal, and explain why the mean of adjacent means need not equal the mean of original row. Endpoint identity: sum of adjacent means equals original sum minus half the sum of first and last values. No recursive refinement, optimization, applied interpolation, physical calculation, model or actual data.

## Quickstart
Python 3.10+ standard library. Fresh extract, no setup/network.
```sh
python -B studio.py review examples/lesson.json
python -B studio.py build examples/lesson.json lesson.zip
python -B studio.py verify examples/lesson.json lesson.zip
```
Review emits exact JSON; open worksheet.txt and answer-key.txt separately. Example [-1,4,1] adjacent means 3/2 and 5/2, sum 4. Original mean 4/3, mean of adjacent means 2. Reversed row means 5/2,3/2. For singleton [5] no adjacent pair, sum zero, pair mean undefined/null; endpoint half-sum 5 and identity 0=5−5.

## Input and method
JSON title 1–100 printable characters no outer whitespace, cases list 1–32; unique id card-[0-9]{1,2}, values invented list of 1–8 signed exact integers -9..9. Reject bool/float, actual records, duplicate/extra fields or empty row. Source bounded16,000 bytes. Native exact tuple expression receives Fractions and makes one overlapping pair step, then separate reversed-row step. Direct sum/endpoint and reversal identities checked. Report explicit 1-based pair position, pair values, exact rational means, sums, endpoint half-sum, original mean and mean of adjacent means (null for none), means_equal null when undefined, identity flag.

## Output/replay
Packet source.json original bytes, report.json exact results, worksheet.txt literal prompts, answer-key.txt complete answers, manifest.json four hashes. Inert text/JSON only. No printer, browser, database, model, service, network or external effect. Build refuses occupied output; verify regenerates exact bytes and rejects mismatch. Exit 0 success, 2 invalid input/output/mismatch. Rebuild at fresh path from unchanged source if needed. No actual printing or human assessment.

## Qualification and provenance
`python -OB -m unittest -v` four native tests including 19,530 exhaustive invented signed rows across lengths1–6, independently computed adjacent means and totals, singleton/undefined, malformed input, literal title, native build/replay, occupied output, altered packet and strict manifest omission/nonregular guards. `python -OB package.py rebuilt.zip` from clean extraction reproduces source archive. See PROVENANCE.md and upstream LICENSE/NOTICE and canonical attribution grant. Original BernsteinBounds unchanged; only one generic elementary arithmetic expression included.
