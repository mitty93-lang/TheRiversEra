# GlyphRows Cards Studio v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Purpose
Offline classroom activity contrasting Unicode codepoint counts and UTF-8 byte counts on invented symbol strips. Learners count rows, all tied longest rows under each metric, total counts, and empty rows. No visual glyph width, grapheme segmentation, accessibility conformance, actual text/document, caption or multimedia processing is claimed.

## Quickstart
Python 3.10+ standard library only. Fresh extract, no setup/network.
```sh
python -B studio.py review examples/lesson.json
python -B studio.py build examples/lesson.json lesson.zip
python -B studio.py verify examples/lesson.json lesson.zip
```
Review emits exact JSON. From generated packet, open worksheet.txt and answer-key.txt separately. Example first row AB with trailing space has three codepoints and three bytes. Second row two 界 symbols has two codepoints and six bytes. Third e + combining acute has two codepoints and three bytes; é has one codepoint and two bytes. Thus different longest-row sets. Zero rows and two empty rows both have maxima zero but different row inventories.

## Input and method
JSON title (1–100 printable characters with no outer whitespace) and cases list 1–32. Each unique case id card-[0-9]{1,2}; rows is list 0–8 raw strings of at most 12 codepoints from A, B, e, é, 界, space, and combining acute accent only. Empty list and empty strings permitted and distinguished. No actual documents/text, newlines, tabs, extra or duplicate keys, numeric or boolean strings fields. Input bounded16,000 bytes. Native pure maximum expression applied separately to raw strings and UTF-8 bytes, no normalization; all raw input retained. Row count, totals, maxima and all tied row indices (1-based), same max-row-set flag, empty rows and no_rows explicit.

## Output and replay
Packet contains source.json (exact original bytes), report.json (literal raw and exact counts), worksheet.txt (prompts), answer-key.txt (complete results), manifest.json (four file hashes). Plain inert text/JSON only, no spreadsheet, browser, database, device, printer, external service or actual text operation. Build refuses existing destinations. Verify computes exact same bytes from unchanged source; mismatches held. Exit 0 success, 2 invalid input/output/mismatch. Rebuild at a new destination from original if needed.

## Qualification and provenance
`python -OB -m unittest -v` covers 4,096 independently hardcoded toy four-row cases, 16,384 individual row witnesses, blank/empty cases, malformed input, literal title, actual native build/replay, occupied output, altered packet and strict manifest nonregular/omission guards. `python -OB package.py rebuilt.zip` from clean extraction reproduces exact ZIP. No actual printing, display measurement or human assessment tested. Original exact excerpt and rights recorded in PROVENANCE.md; upstream/LICENSE/NOTICE and canonical grant retained. Prior CuePace unchanged, only one pure arithmetic expression included, no timing or caption workflow.
