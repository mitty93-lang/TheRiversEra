# ATHOS EvenPair Cards v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Purpose
Offline elementary even/odd addition lesson. Two invented paper rows contain signed numbers and may repeat values. For each ordered position pair (one left and one right), classify sum as even or odd. Count four parity categories, reconcile even and odd totals. Zero is even and negative numbers use usual parity. This is a tiny classroom number table, not cryptography, probability, statistical inference, optimization, model, actual records or operational action.

## Quickstart
Python 3.10+ standard library. Fresh extraction; no setup/network.
```sh
python -B studio.py review examples/lesson.json
python -B studio.py build examples/lesson.json lesson.zip
python -B studio.py verify examples/lesson.json lesson.zip
```
Review emits exact JSON. Open worksheet.txt and answer-key.txt separately. Example left [0,-1,2], right [2,3] forms six pairs: even/odd, odd/even, even/odd, giving three even sums and three odd. Left [-1,3] right [1,-3] yields four odd+odd pairs, all sums even. Each position counts even if values repeat.

## Input and method
JSON title 1–100 printable chars no outer whitespace; cases array1–32. Unique id card-[0-9]{1,2}; left/right nonempty lists 1–6 exact integers -6..6. No bool/float, actual records, additional/duplicate fields. Source bounded16,000 bytes. Native original even-sum predicate invoked for every toy left/right position pair. Independent counts of even-even, odd-odd, even-odd, odd-even reconcile with table, total = length(left) × length(right). Report table and all four counts, total even/odd sums, equal-count flag.

## Output and replay
Packet contains source.json exact original, report.json integer counts and literal table, worksheet.txt prompts, answer-key.txt complete results, manifest.json four hashes. Inert text/JSON only, no printer, browser, database, network or external effect. Build refuses occupied output; verify reproduces exact bytes and rejects mismatch. Exit 0 success, 2 invalid source/output/mismatch. Rebuild at fresh destination from unchanged source if needed. No actual printing/human review.

## Qualification/provenance
`python -OB -m unittest -v` four local tests, 2,401 exhaustive invented two-card pair rows and 9,604 independent literal even-number sum witnesses, sign and zero controls, malformed input, literal title, native CLI build/replay, occupied output, altered packet and strict regular-file manifest omission/nonregular guards. `python -OB package.py rebuilt.zip` from clean extraction reproduces source archive. See PROVENANCE.md and upstream LICENSE/NOTICE and canonical attribution grant. Historical GaussMoment unchanged; only one pure elementary predicate retained.
