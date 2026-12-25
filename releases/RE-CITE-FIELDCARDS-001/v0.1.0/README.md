# FieldCards Classroom Studio v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Purpose
An offline classroom worksheet comparing three invented field labels on paper cards. Teach the difference between same normalized label, different label, and an explicitly unfilled field. Compare fixed fictional words only; no scholarly claims, citation audit, identity, actual document, registry record or network. Preserve raw label spellings in exact output.

## Quickstart
Python 3.10+ standard library. Extract into a fresh directory; no setup or network.
```sh
python -B studio.py review examples/lesson.json
python -B studio.py build examples/lesson.json lesson.zip
python -B studio.py verify examples/lesson.json lesson.zip
```
Review emits exact JSON; open worksheet.txt and answer-key.txt separately from built packet. Example alpha vs " ALPHA " same; red vs blue different; café vs null unfilled. The three totals are one each. Second case shows café composed/decomposed and casefold equality, plus a folded tab/space.

## Input and method
JSON title (1–100 printable characters with no outer whitespace) and cases list 1–32. Each case id is unique card-[0-9]{1,2}, left/right objects contain exactly heading, kind, label. Left fields must contain invented vocabulary only: alpha, beta, red, blue, café, red blue, with restricted case variants, spaces/tabs and acute combining accent allowed; each string 1–24 characters. Right allows same forms or null (unfilled). No extra fields or duplicate JSON keys, actual data, booleans or numbers as labels. Input bounded 16,000 bytes. Native original normalized function applies NFC, whitespace collapse and casefold on permitted labels. Unfilled is separate from difference and never counted same. Report contains raw left/right values, normalized versions and status per field, counts and all_fields_same. Worksheet displays JSON string escaping so tabs and null are visible.

## Persistence and replay
Packet contains source.json (original bytes), report.json (results/provenance), worksheet.txt (literal prompts), answer-key.txt (exact answers), manifest.json (four SHA256 byte hashes). Inert text/JSON only; no spreadsheet, browser, printer, database, actual identity, publication, registry or external effects. Build requires new destination and refuses overwrite; verify reconstructs exact bytes and rejects altered packets. Exit 0 success, 2 invalid input/output or mismatch. To recover rebuild at fresh destination from original unchanged source.

## Qualification and provenance
`python -OB -m unittest -v` checks fixed vocabulary using independently labeled 175,616 toy three-field combinations, missing/different/same, native CLI build/replay, malformed input, literal text, occupied output, altered packet and strict manifest omission/nonregular guards. `python -OB package.py rebuilt.zip` reproduces the source ZIP. No actual human review/printing tested. PROVENANCE.md records original source and license pins; upstream/LICENSE and NOTICE plus canonical attribution grant retained. Prior CiteGate unchanged and only pure normalization function included.
