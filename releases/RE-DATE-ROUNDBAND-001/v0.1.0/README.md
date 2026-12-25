# RoundBand Cards Studio v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Purpose
Offline elementary decimal rounding worksheet: given a signed invented number of millionths, write exact decimal, round toward negative infinity and positive infinity at three decimal places, then nearest with ties to even. Compare bracket endpoints, exact-grid and halfway flags. No actual measurement/assay, statistical uncertainty, science, age calculation, operation or optimization.

## Quickstart
Python 3.10+ standard library. Extract new source directory; no network/setup.
```sh
python -B studio.py review examples/lesson.json
python -B studio.py build examples/lesson.json lesson.zip
python -B studio.py verify examples/lesson.json lesson.zip
```
Review emits JSON; open worksheet.txt and answer-key.txt separately. -1500 millionths = -0.001500; floor -0.002, ceiling -0.001, half-even -0.002. -500 millionths gives floor -0.001, ceiling 0.000, nearest 0.000 (zero display canonicalized). 1000 millionths is exactly 0.001; 2500 millionths = 0.002500, nearest 0.002. These are decimal-grid rounding operations, not confidence intervals.

## Input and arithmetic
JSON title 1–100 printable chars no outer whitespace, cases list 1–32. Each unique id card-[0-9]{1,2}; millionths exact signed integer -9,999,999..9,999,999. No extra fields, duplicate keys, boolean, float, real data, quoted numerics or nonfinite values. Source bounded16,000 bytes. Exact Decimal scaling by 10^-6. Native original function quantizes to 0.001 with ROUND_FLOOR, ROUND_CEILING, ROUND_HALF_EVEN, canonicalizes zero, and renders fixed point. Exact bracket and nearest inclusion checked; rational gaps from each endpoint, exact-grid/halfway and nearest endpoint flags. Both nearest endpoint flags true for exact grid values. Halfway excludes coincident endpoints.

## Output and replay
Packet contains source.json exact original, report.json exact decimal strings and rational gaps, worksheet.txt literal prompts, answer-key.txt complete results, manifest.json four file hashes. Inert JSON/text only. No printer, browser, database, real documents or external effect. Build refuses occupied output; verify regenerates exact bytes and rejects mismatches. Exit 0 success, 2 invalid source/output/mismatch. To recover rebuild at fresh destination from unchanged source. No actual printing/human assessment.

## Qualification and rights
`python -OB -m unittest -v` four native tests including 20,005 independent integer-grid rounding references around zero and both bounds, all three modes, exact grid, halfway and rational gaps, malformed input, literal title, native CLI replay, occupied output, altered packet and strict root manifest omission/nonregular guards. `python -OB package.py rebuilt.zip` from clean extraction reproduces source archive. Exact original source and license in PROVENANCE.md; upstream LICENSE/NOTICE and canonical grant retained. Original AgeBasis unchanged/not bundled, only generic decimal formatter.
