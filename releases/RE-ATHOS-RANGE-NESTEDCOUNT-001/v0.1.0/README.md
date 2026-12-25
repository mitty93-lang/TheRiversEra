# ATHOS NestedCount Cards v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Purpose
Offline classroom counting exercise on an invented roster of numbered paper cards 1..n. Given an authored prefix of first i labels and a subset size k, count all k-card subsets, those wholly contained in prefix, and all others (at least one label outside prefix). Write exact count fractions. No sampling/random draw, probability inference, actual selection, optimization, real data, model or physical operation.

## Quickstart
Python 3.10+ standard library; fresh extraction, no setup/network.
```sh
python -B studio.py review examples/lesson.json
python -B studio.py build examples/lesson.json lesson.zip
python -B studio.py verify examples/lesson.json lesson.zip
```
Review returns exact JSON; open worksheet.txt and answer-key.txt separately. Example n=5, i=3, k=2: ten possible subsets, three wholly in prefix, seven not wholly; exact count fractions 3/10 and 7/10. With n=4,i=1,k=2, prefix contains none. The single empty subset is wholly in every prefix even when n=i=0.

## Input/method
JSON title 1–100 printable chars no outer whitespace; cases list 1–32; unique id card-[0-9]{1,2}, total_cards n integer 0..10, prefix_cards i and subset_size k exact integers 0..n. No bool/float, actual roster/data, extra/duplicate fields. Source bounded16,000 bytes. Exact binomial counts from comb(n,k) and comb(i,k), with latter zero when k>i, ratio from original pure expression; denominator never zero under stated domain. Other count is total minus prefix; exact ratios sum to one. No subset enumeration in native output, only counts. Independent test enumerates toy paper labels for proof. Report none/all/empty flags explicitly.

## Output/replay
Packet includes source.json exact original, report.json exact count/rational results, worksheet.txt literal prompts, answer-key.txt complete answers, manifest.json four hashes. Inert text/JSON, no printer, browser, database, network or external effect. Build refuses occupied output; verify reconstructs exact bytes and rejects mismatch. Exit 0 success, 2 invalid input/output/mismatch. Rebuild at fresh output from original unchanged source if needed. No actual printing or human review.

## Qualification and provenance
`python -OB -m unittest -v` four tests including 506 complete toy count cases (all 0..10 roster sizes, prefixes and subset sizes), literal subset membership reference, malformed input, literal title, actual native build/replay, occupied output, altered packet and strict regular-file manifest omission/nonregular guards. `python -OB package.py rebuilt.zip` from fresh extraction reproduces exact bytes. Original source and rights in PROVENANCE.md; upstream LICENSE/NOTICE and canonical grant retained. Prior BernsteinBounds unchanged and not bundled; only original pure count ratio retained.
