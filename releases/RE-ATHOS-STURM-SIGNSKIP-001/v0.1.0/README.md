# ATHOS SignSkip Cards v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Purpose
Offline elementary classroom counting of changes in invented ordered paper signs +,0,-. Raw adjacent changes compare every neighboring symbol; zero-skipped sign flips compare consecutive nonzero signs, keeping original positions and the number of zeros between them. Distinct definitions, never inferred missing values. No root counting/solving, Sturm method, technical modelling, actual data, prediction, optimization or operational use.

## Quickstart
Python 3.10+ standard library only. Fresh source extract, no setup/network.
```sh
python -B studio.py review examples/lesson.json
python -B studio.py build examples/lesson.json lesson.zip
python -B studio.py verify examples/lesson.json lesson.zip
```
Review emits JSON; open worksheet.txt and answer-key.txt separately. Example +0+0- raw changes four; nonzero row ++-, one flip from original position3 to position5, with one skipped zero. All-zero row has zero nonzero flips and no nonzero pair, but retains original zeros. A single nonzero sign likewise has no nonzero pair. Raw adjacent changes can include zero transitions and are not sign flips.

## Input/method
JSON title 1–100 printable chars no outer whitespace; cases list1–32; unique id card-[0-9]{1,2}; signs string 1–10 from literal ASCII +, 0 and - only. No other characters, negatives expressed as numbers, bool, extra/duplicate keys, actual data. Source bounded16,000 bytes. Original pure variation function removes zeros and counts differing neighboring signs. Independently track each nonzero pair with original 1-based positions, skipped zeros and flip flag, compare native count. Report raw symbol-change destination positions, counts, original zero/nonzero positions, remaining sequence, original paired positions, flags and zero-skipped count. Raw changes count symbol inequality only.

## Output and replay
Packet source.json original bytes, report.json exact literal counts/pairs, worksheet.txt prompts, answer-key.txt complete answers, manifest.json four hashes. Inert plain text/JSON, no actual documents/printing, browser, database, hardware, network or external effect. Build refuses occupied output; verify reconstructs exact bytes and holds mismatch. Exit0 success,2 invalid input/output/mismatch. Rebuild fresh destination from original unchanged source. No human assessment tested.

## Qualification and provenance
`python -OB -m unittest -v` four native tests including 9,840 exhaustive invented sign rows length1–8, independent previous-nonzero state tracking, raw adjacency checks, original position and zero controls; malformed input, literal title, native replay, occupied output, altered packet and strict manifest omission/nonregular held. `python -OB package.py rebuilt.zip` from clean extraction reproduces exact ZIP. See PROVENANCE.md, upstream LICENSE/NOTICE and canonical attribution grant. Historical RootWitness unchanged, only one pure counting function retained.
