# ATHOS TripleCards Studio v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Intended workflow
Offline elementary classroom practice with invented signed numbers on three blank paper slots. Add and subtract corresponding slots, identify zero slots, and reverse each operation to recover the original left card. Students see the difference between an entirely zero sum and an entirely zero difference. This is elementary arithmetic, not physical dimensions, vectors in applied engineering, expression execution, optimization, or actual records.

## Install and quickstart
Python 3.10+ standard library only. Extract into a new directory. No network/setup.
```sh
python -B studio.py review examples/lesson.json
python -B studio.py build examples/lesson.json lesson.zip
python -B studio.py verify examples/lesson.json lesson.zip
```
Review prints exact results. Build creates a new ZIP with worksheet and key. Open the two plain text files separately. Example left [1,-2,3] right [-1,2,-3]: sum [0,0,0], difference [2,-4,6]. Sum minus right and difference plus right both recover left [1,-2,3]. Second example uses equal input cards and every difference is zero instead.

## Input and limits
JSON object with title (1–100 printable characters, no outer whitespace) and cases, a list of 1–32 objects. Each case holds unique id matching card-[0-9]{1,2}, left and right exact lists of three signed integers each -9..9. No boolean, float, missing/extra fields, duplicate JSON keys, nonfinite values or actual records. Input bounded 16,000 bytes. Output fields include sum, difference, reverse_sum, reverse_difference, 1-based zero slot lists, and whole-row zero flags.

## Method and output
Validated signed triples are combined by exact original tuple arithmetic selecting either addition or subtraction with fixed internal operation markers. Reversal is checked using exact integer arithmetic. No expression input or parsing; neither dimensions nor physical units are accepted. Packet contains source.json (original bytes), report.json (results and provenance), worksheet.txt (questions), answer-key.txt (complete answers), manifest.json (four member hashes). All files inert literal plain text/JSON. No database, service, spreadsheet, hardware, or externally visible effects. Build refuses occupied or symlink destinations. Verify reproduces every byte from the same original. Exit 0 success, exit 2 invalid source, output or replay. To recover, rebuild from unchanged source at a fresh destination.

## Qualification and provenance
`python -OB -m unittest -v` checks 15,625 exhaustive invented triple pairs by independent direct arithmetic, native CLI build/replay, malformed inputs, literal title, output collision, altered packet and strict root manifest omission/nonregular guards. From fresh source extraction run `python -OB package.py rebuilt.zip` to reproduce exact ZIP bytes. No real printing or human assessment validated. See PROVENANCE.md, upstream/LICENSE, upstream/NOTICE and canonical attribution license. Prior DimensionSheet is unmodified; this new product uses only one pure abstract tuple expression.
