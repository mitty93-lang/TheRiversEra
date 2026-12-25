# NeighborProduct Cards Studio v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Purpose
Offline elementary multiplication worksheet with two invented paper-number rows. Multiply each adjacent pair once, sum signed products, compare reverse row and compare counts versus original order. Students see that equal multisets may have different adjacent-product sums, while reversal preserves each row's sum. This is a static toy arithmetic exercise; no actual measurements, correlation, statistics, model, fitting, optimization, data audit or operations.

## Quickstart
Python 3.10+ standard library. Fresh extract; no setup/network.
```sh
python -B studio.py review examples/lesson.json
python -B studio.py build examples/lesson.json lesson.zip
python -B studio.py verify examples/lesson.json lesson.zip
```
Review emits exact JSON. Open worksheet.txt and answer-key.txt separately. Example [1,2,3] products 2,6 total8; [1,3,2] products3,6 total9. Same multiset but different order and sum. Reversal [3,2,1] preserves original total8. Singleton has no adjacent pair and sum zero.

## Input/method
JSON title 1–100 printable characters no outer whitespace, cases list1–32. Each unique id card-[0-9]{1,2}; left/right equal-length nonempty lists1–8 exact integers -6..6. No bool/float, actual data, extra/duplicate keys. Input bounded16,000 bytes. Native original pure sum of adjacent products with independent per-pair arithmetic check, reversal identity, sign counts, pair count; compare authored rows only, no reordering or optimizing. Report values/products/totals/positive-negative-zero counts, same multiset, same order, same total, right-minus-left total.

## Output and replay
Packet source.json exact original, report.json integer results, worksheet.txt literal prompts, answer-key.txt complete answers, manifest.json four hashes. Inert text/JSON only; no browser, printer, database, network or external effect. Build refuses occupied output; verify regenerates exact bytes and rejects mismatches. Exit 0 success, 2 invalid source/output/mismatch. Rebuild at fresh destination from unchanged input if needed. No actual document work or human assessment.

## Qualification and provenance
`python -OB -m unittest -v` four local tests including 15,625 exhaustive invented three-card row pairs, 62,500 independently repeated-addition adjacent products, singleton/reversal/count difference, malformed input, literal title, native CLI build/replay, occupied output, altered packet and strict regular-file manifest omission/nonregular guards. `python -OB package.py rebuilt.zip` from fresh extraction reproduces exact bytes. See PROVENANCE.md and upstream LICENSE/NOTICE and canonical attribution grant. Historical SpreadProof unchanged; only one elementary sum expression retained.
