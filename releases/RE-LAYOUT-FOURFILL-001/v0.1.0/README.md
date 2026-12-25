# FourFill Cards Studio v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Purpose and user workflow
Offline elementary classroom number exercise on drawing groups of four paper-token spaces. For two invented token counts calculate separate groups and empty slots, then compute the same quantities for their arithmetic sum. Students distinguish equal counts from equal group counts and a filled last group from the absence of any groups. This is a fixed arithmetic equality demonstration, not a packing or printing optimizer, page layout, allocation, actual records or operational workflow.

## Install and quickstart
Python 3.10+ standard library only. Extract into fresh directory, no setup or network.
```sh
python -B studio.py review examples/lesson.json
python -B studio.py build examples/lesson.json lesson.zip
python -B studio.py verify examples/lesson.json lesson.zip
```
Review returns exact JSON. Build produces a fresh ZIP. Open worksheet.txt and answer-key.txt separately. Example left 1 right 3: both require one four-slot group, three and one empty slots respectively. Separate total two groups and four empty slots; arithmetic sum four requires one group and zero empty slots. Equal group count, different token counts. For zero plus zero both group counts zero, and no last group exists.

## Input and methods
JSON object title (1–100 printable characters, no outer whitespace), cases list 1–32; each unique id card-[0-9]{1,2}, left and right exact integers 0–32 only. No booleans/floats/actual data, extra fields, duplicate keys or nonfinite values. Source bounded 16,000 bytes. Native excerpt computes 4*((length+3)//4), yielding nearest multiple of four at or above count. Groups divided by four and empty slots = rounded count minus token count. Combined total computed on sum (0–64), separate total is sum of per-count group values. Signed combined-minus-separate fields are arithmetic differences only, not recommendations. No placement, selection or search.

## Outputs and recovery
Packet contains source.json (exact original input), report.json (counts, groups, slots, empty slots, equality flags and explicit signed differences), worksheet.txt (prompts), answer-key.txt (literal complete results), manifest.json (four member hashes). Inert text and JSON only. No browser, printer, hardware, database, network or external service. Build refuses occupied destination; verify compares exact archive bytes on same input and holds altered packets. Exit 0 success, exit 2 malformed input/output failure or mismatch. Rebuild from unchanged source at new destination if needed. No actual printing performed.

## Qualification, rights and previous version
Run `python -OB -m unittest -v` for 1,089 complete invented pair cases with 3,267 independent repeated-four-slot references, malformed input, literal title, actual build/replay, occupied output, altered packet and strict regular manifest nonregular/omission guards. `python -OB package.py rebuilt.zip` from clean source reproduces exact bytes. See PROVENANCE.md and upstream/LICENSE, NOTICE; canonical attribution grant included for new material. Original PageNest is unchanged; new classroom cards use only one pure arithmetic expression.
