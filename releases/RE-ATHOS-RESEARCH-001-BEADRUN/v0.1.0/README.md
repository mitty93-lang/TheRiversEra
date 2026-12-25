# ATHOS BeadRun Cards v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Purpose and intended users

A classroom worksheet builder for teachers introducing grouping, counting and arrangement. Invent two complete rows of red and blue paper-bead symbols; learners count maximal consecutive same-color runs, locate their one-based endpoints, compare color counts with order, and calculate signed changes. Example rows with identical color counts may have very different numbers and lengths of runs. No random trials, probability, actual beads or measurements, real-world signals, optimization, models, cyber/crypto, network or external activity. Unlike ColorCount's unordered subsets, this examines two explicitly authored complete strings; unlike NumberRun's consecutive integer set ranges, repeated neighboring bead symbols define runs. Original RunOdds contributes only the elementary increment and maximum expressions, not its probability program or state model.

## Install and use

Extract in local writable folder; Python 3.10+ standard library. Windows use py -3. No account, external dependencies or network.

    python -B studio.py review examples/lesson.json
    python -B studio.py build examples/lesson.json lesson.zip
    python -B studio.py verify examples/lesson.json lesson.zip

Extract the generated packet, use worksheet.txt alone for the learner and answer-key.txt for teacher. Example RRRBBB vs RBRBRB has 3 red and3 blue each, first has2 runs and maximum3 for both colors, second has6 runs and maximum1 each. Signed run-count change +4, both longest-run changes −2. Reversing R R B R B gives B R B R R; color counts and overall longest lengths agree but sequence is different. BBBB has no red bead and longest red run zero. No actual randomness or physical actuation.

## Authoring

Strict UTF-8 JSON root title, cases; title trimmed printable 1–100 characters. Cases1–24, each exact id/first/second; unique card- followed by1–2 digits, two R/B-only strings same length1–12. R and B are uppercase invented labels; no other symbols, whitespace, empty/unknown values, actual data or runtime patterns. Input ≤16KB, duplicate/unknown fields and malformed data rejected.

## Method and architecture

Authored complete fictional bead rows → exact parent fragment pin → literal consecutive group scan → start/end/length and counts → original pure increment/maximum arithmetic cross-check for each color → compare authored rows and signed differences → inert worksheet, key and report. Positions start at1; change position is the position of a new run (other than first), changed position compares two strings at the same index. Longest run for absent color is zero. Run-count difference and color-longest differences are second minus first. Same counts, same complete order and same longest lengths are separate Boolean facts. No search, inference, optimization or automatic row construction. Original source has no operational program in this archive.

## CLI and output

review SOURCE prints report JSON read-only; build SOURCE OUTPUT writes fresh exclusive ZIP; verify SOURCE PACKET regenerates every byte from independently retained exact source and rejects any modification. Files source.json original bytes, report.json explicit runs, endpoints, per-color counts, differences and flags, worksheet.txt unanswered exercise, answer-key.txt exact solutions, manifest.json payload SHA256. All outputs inert text/JSON, no active representation, external navigation, actual printing or source changes. Keep trusted original source and use new paths for revisions. No database or service. Exit0 success, exit2 invalid source, nonregular input, occupied/missing output or replay mismatch. Digest is integrity evidence, not signer identity. Same runtime/compression library required for exact rebuild.

## Qualification and rights

    sha256sum -c SHA256SUMS
    python -OB -m unittest -v
    python -OB package.py fresh.zip

Actual native CLI, 8,190 exhaustive independent literal bead rows and 256 paired sequence references, strict malformed/literal outputs, altered/rehashed packet, optimized root nonregular/omission guards. Original RunOdds and tranche remain unchanged; only the exact two arithmetic source expressions and original MIT/NOTICE retained with the canonical additional-work license. See PROVENANCE.md. Private candidate.
