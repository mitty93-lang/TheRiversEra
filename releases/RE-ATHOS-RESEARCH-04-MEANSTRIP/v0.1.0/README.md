# ATHOS MeanStrip Cards v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Purpose and workflow
An offline classroom packet builder for exact arithmetic with repeated paper cards. Each invented row has a copy count and two signed integers. Work out the exact pair mean, multiply it by the authored number of identical copies, then compute the overall mean across copies. This separates a mean of groups from a mean of individual repeated items. No real observations, geometry, physics, statistics inference, sampling, numerical quadrature or operational application.

## Installation and quickstart
Extract this source ZIP into a new directory; Python 3.10+ standard library only. No network or install step.
```sh
python -B studio.py review examples/lesson.json
python -B studio.py build examples/lesson.json lesson.zip
python -B studio.py verify examples/lesson.json lesson.zip
```
Use review to inspect exact JSON. Build creates only a fresh output ZIP; open its worksheet.txt and answer-key.txt separately in a plain text editor for the exercise. The example first card has three copies of [0,1] and two copies of [-1,2]; both pair means are 1/2, the repeated sums are 3/2 and 1, total is 5/2 for five copies, overall mean 1/2. Compare with card-2's zero means.

## Input contract
JSON object with printable title (1–100 characters, no leading/trailing whitespace) and 1–32 cases. Each case contains unique id matching card-[0-9]{1,2} and 1–8 rows. Every row is [copies,left,right], with exact integers only: copies 1..8, values -12..12; arrays cannot be empty. No extra fields, booleans, floating values, nonfinite values or duplicate JSON fields. Input bounded 16,000 bytes. Invent fictional values only; no private records.

## Arithmetic and output
The native original excerpt evaluates (b[0]-a[0])*(b[1]+a[1])/2 on abstract exact rational tuples (0,left),(copies,right). All computations use Fraction and an independent exact consistency expression. Grand mean divides the sum by total copies, not row count. Equal pair means is explicitly reported, and can be true when original signed pairs differ. Each packet has source.json (verbatim supplied exercise), report.json (exact rational strings, row results, counts), worksheet.txt (prompts), answer-key.txt (complete exact results), manifest.json (four literal byte hashes). All output inert text and JSON, no spreadsheet, HTML or execution. The packet may be verified later against the same source bytes; no database or external persistence. Local files only. Build refuses existing destination; choose a new path rather than overwrite. Verification rejects any differing packet bytes; rebuild from unchanged source. Exit 0 success, 2 held invalid input/output or mismatch. Do not treat an exact replay as cryptographic identity or human approval.

## Qualification and provenance
Run `python -OB -m unittest -v` for local tests including 5,625 separate direct expanded paper-card reference cases, native CLI replay, no overwrite, altered packet, malformed input and strict distribution manifest checks. Run `python -OB package.py rebuilt.zip` from fresh extraction for deterministic source archive; compare bytes. No physical activity or hardware validated. Provenance and prior original exact rights are recorded in PROVENANCE.md; upstream/LICENSE and NOTICE are retained, canonical attribution grant for new material included separately. This version introduces worksheet/key workflow independent of original SampleArea; no prior release modified.
