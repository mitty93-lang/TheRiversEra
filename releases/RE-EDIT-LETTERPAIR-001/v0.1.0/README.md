# LetterPair Cards Studio v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Purpose
Offline classroom exercises comparing two invented A/B/C letter-card strips without rearranging them. Learners mark equal and unequal positions, count matches, calculate the exact matching fraction, and complete a 3 by 3 ordered pair table. Equal symbol counts are not the same as identical position-by-position strips. This is not edit distance, optimization, text identification, real document comparison, or scoring of actual learners.

## Quickstart
Python 3.10+ standard library; extract in a new directory, no setup or network.
```sh
python -B studio.py review examples/lesson.json
python -B studio.py build examples/lesson.json lesson.zip
python -B studio.py verify examples/lesson.json lesson.zip
```
Review shows exact JSON; open worksheet.txt and answer-key.txt from the generated ZIP separately. Example ABC versus BAC matches only position 3, exact fraction 1/3; symbol counts are equal, but positions are not. The pair table has A→B, B→A, C→C each one; all other entries zero. AAA versus AAA matches all, AAA versus CCC matches none.

## Inputs
A JSON object with title (1–100 printable characters, no outer whitespace) and cases, a list of 1–32 objects. Every case has a unique id of the form card-[0-9]{1,2}, before and after. These are equal-length strings 1–8 characters and uppercase A/B/C exclusively. No spacing inside strings, no empty strips, no actual text, no extra or duplicate keys. Files bounded 16,000 bytes. Booleans and nonstrings held.

## Outputs and architecture
Validate the input, classify each fixed pair using the exact parent's one conditional expression, then compute counts and independent invariants. The labels keep and substitute describe supplied symbols only, do not change any entry. The native class label and unchanged source are reported. Each packet contains source.json (original bytes), report.json (positions, labels, counts, reduced exact fraction, same-symbol-count flag, 3x3 ordered table), worksheet.txt (prompts), answer-key.txt (exact rows), manifest.json (hashes of the other four files). Pure inert text and JSON; no browser, spreadsheet or other execution. No database or remote service. Output must be new; build will not overwrite existing data. Verify reproduces exact bytes from same input. A different source or packet is held rather than overwritten. Exit 0 success, 2 invalid input or mismatch. Keep packet and source separate for later exact replay.

## Qualification
`python -OB -m unittest -v` executes native tests with 7,380 complete direct toy-strip comparisons and all nine pair cells per comparison, malformed input, literal title, replay, no overwrite, altered packet and manifest omission, symlink and directory checks. `python -OB package.py rebuilt.zip` deterministically rebuilds the source archive; compare exact bytes. No real printing or human assessment tested. See PROVENANCE.md and upstream/LICENSE, upstream/NOTICE; canonical attribution grant included. Historical EditTrace is unchanged; new product exercises authored aligned card rows only.
