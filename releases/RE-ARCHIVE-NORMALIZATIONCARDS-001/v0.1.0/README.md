# NormalizationCards Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. The Rivers Era educational text preservation research.

## Purpose

A local classroom worksheet about canonical composition of invented Unicode text cards. Compare the exact original character sequence, NFC-composed sequence and UTF-8 byte lengths; classify each pair as exact, canonical-only or distinct. The original NFCInventory groups text labels by canonical normalization and exact duplication. NormalizationCards adds named fictional text-card lessons, explicit code-point witnesses, pair classifications and separate learner/answer outputs. No filesystem names are inspected, opened, renamed, compared or merged; no case/compatibility folding, identity inference, spoof analysis, actual records, network or security application.

## Run

Extract to writable local directory. Python 3.10+ standard library only, no account, network or dependency.

    python -B normalizationcards.py build EXAMPLE.json lesson.zip
    python -B normalizationcards.py verify EXAMPLE.json lesson.zip d2786427fd90e5762925b3d6cb8f19a6d28643350d87ebd502abcaa540e8cf66

For a different source use the actual digest printed by build. Extract worksheet.txt separately for the learner, then check answer-key.txt and report.json. Example e followed by combining acute accent (U+0065 U+0301) composes to U+00E9. Its literal UTF-8 sequence is3 bytes, composed sequence2 bytes. Original characters remain preserved in the packet. The six fictional cards yield 15 pairs: exact1, canonical-only3, distinct11. These are comparisons of invented classroom tokens, not evidence about real identities or files.

## Author a lesson

    {"schema":"rivers.normalizationcards.lesson.v1","title":"Invented letter card","cards":[{"id":"a","text":"é"},{"id":"b","text":"é"}]}

Save as practice.json, build practice.json practice.zip. Root exactly schema/title/cards; strict UTF-8 JSON ≤64 KiB, unique keys. Title trimmed printable1–120 characters. 2–32 cards, exact id/text; unique lowercase letter-leading IDs, lowercase letters/digits/hyphens max32. Text is trimmed printable1–40 original code points; no controls, invalid Unicode, slash/backslash/colon or paths. Use invented simple letter/mark text only. Exact string equality compares original code-point sequences; canonical-only means differing original sequences normalize to the same NFC text; distinct means differing NFC text. UTF-8 byte counts describe encoding lengths, not visible character count. Unicode runtime database version is recorded, so use same runtime for byte-exact replay.

## Method and output

For each card, retain literal string and NFC text, ordered hexadecimal code-point labels (U+...), literal/composed UTF-8 byte lengths and changed flag. Classify every unordered card pair once in authored order. Original native NFCInventory audit is run only on the synthesized list of the same fictional text labels, and its exact duplicate/canonical group results are reconciled against the independently grouped card rows. Original text is never rewritten or acted on.

Packet:
- lesson.json exact authored input bytes.
- worksheet.txt literal invented cards, source code points and blank NFC/relation prompts.
- answer-key.txt composed points, byte lengths and pair categories.
- report.json schema/title/credit/source SHA, Unicode version, card details, pair counts and individual relations, exact original native audit.
- manifest.json SHA256 values for four payloads.

Build and verify share an 8 MiB packet cap checked before destination creation. Build requires a fresh absent .zip and prints SHA, exit0. Verify takes independently retained digest and exact original source; reconstructs and compares every byte. Malformed input, overbound packet, wrong source, occupied output or repinned alteration exits2. Overbound packet creates no new file. If storage interrupted, use another absent path. Retain source and trusted digest; SHA identifies bytes, not a signature. No external operations.

## Qualification and rights

    python -B -m unittest -v
    (cd upstream && python -B -m unittest -v)
    sha256sum -c SHA256SUMS
    python -OB package.py fresh.zip

Five integrated tests with 11 independently hand-authored canonical composition examples and 55 pair witnesses, byte lengths and codepoint checks; actual CLI exact replay, altered/re-pinned packet rejection, pre-output cap and optimized absent/directory/exact-byte symlink/omitted manifest guards. Six unchanged original tests include 15 selected Unicode conformance vectors and original canonical/duplicate checks. Complete exact original archive/source preserved, including original Unicode vector credit/terms separately identified. Original MIT and canonical additional attribution retain exact bytes. Same-runtime deterministic archive fixed inventory and original pins. No original full Unicode dataset copied beyond existing selected licensed vector fixture. See PROVENANCE.md, LICENSE, NOTICE, LICENSE-SYNTHICSOFT-ATTRIBUTION.
