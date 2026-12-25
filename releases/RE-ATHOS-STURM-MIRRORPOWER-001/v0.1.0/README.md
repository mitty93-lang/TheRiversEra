# ATHOS MirrorPower Cards v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Purpose
Offline elementary symbolic algebra with invented coefficient cards at a disclosed integer and its negative. Split coefficients into even and odd powers; compute both values and verify half sum equals even contribution and half difference equals odd contribution. A coincidental equality at one argument pair does not prove absence of odd terms. No root solving, applied physical algebra, model, optimization, extrapolation, real data or operational application.

## Quickstart
Python 3.10+ standard library. Fresh source extraction, no setup/network.
```sh
python -B studio.py review examples/lesson.json
python -B studio.py build examples/lesson.json lesson.zip
python -B studio.py verify examples/lesson.json lesson.zip
```
Review emits exact JSON. View worksheet.txt and answer-key.txt separately. Example coefficients [1,2,3] low first at t=2 gives P(2)=17, P(-2)=9, even contribution13, odd4. Half sum13, half difference4. For [1,2] at t=0 both values equal1 but odd coefficient remains nonzero. Zero polynomial has no even or odd terms and both values zero.

## Input and method
JSON title 1–100 printable chars no outer whitespace; cases list1–32; unique id card-[0-9]{1,2}, coefficients list1–6 exact integers -3..3, argument exact integer -3..3. No bool/float/actual data/duplicate or extra fields. Source bounded16,000 bytes. Exact native Horner evaluation function at authored points only, with high slots retained, formal even/odd rows zeroed outside each parity. Independently check two identities plus half-sum/difference. Report exact rational strings for argument/mirror and contributions, coefficient flags no-even/no-odd and zero-polynomial separate from value equality/opposite flags. No symbolic solving or inference.

## Output/replay
Packet contains source.json exact original, report.json exact quantities, worksheet.txt prompts, answer-key.txt complete answers, manifest.json four hashes. Inert text/JSON only. No printer, browser, database, network or external effect. Build refuses occupied path; verify regenerates exact bytes and rejects mismatch. Exit0 success,2 invalid source/output/mismatch. Rebuild at fresh output from unchanged source as needed. No actual printing or human assessment tested.

## Qualification and provenance
`python -OB -m unittest -v` four native tests including 27,335 exhaustive invented coefficient/argument combinations, independent expanded power-sum witnesses, zero and coincidence flags, malformed input, literal title, native CLI/replay, occupied output, altered packet and strict manifest omission/nonregular guards. `python -OB package.py rebuilt.zip` from clean extraction reproduces exact source archive. Exact original source and rights in PROVENANCE.md, upstream LICENSE/NOTICE and canonical attribution grant. Original RootWitness unchanged; only generic pure evaluator included.
