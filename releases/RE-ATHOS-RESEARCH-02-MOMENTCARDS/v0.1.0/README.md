# ATHOS MomentCards Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Purpose and users

An elementary offline classroom worksheet for computing three position-weighted sums of complete invented number-card rows. Teachers author two small rows of toy integers; learners compare unweighted sum, position-weighted sum and squared-position-weighted sum. The separate teacher key shows every product and signed change and whether each sum agrees. It teaches multiplication, signed subtraction, ordinary finite sums and how changing card order can change weighted sums even when the unweighted total agrees. No unknown values reconstructed, actual records, checksum/security process, physical application, optimization, model, network or external activity. Unlike SumTiles, no tuple enumeration; unlike SpanCards, no missing values or extremum/range; unlike CenterShift, no centering or variance. Original CountRecover contributes only an elementary pure three-sum function, not erased-record recovery.

## Install and run

Extract locally to writable folder. Python 3.10+ standard library; Windows use py -3. No dependency/account/network.

    python -B studio.py review examples/lesson.json
    python -B studio.py build examples/lesson.json lesson.zip
    python -B studio.py verify examples/lesson.json lesson.zip

Open worksheet.txt separately for learners and answer-key.txt for teacher. Example before 1,3,0,2 and after 2,0,3,1 have sums 6,15,45 and 6,15,45 respectively, despite distinct complete rows. Students calculate each position's products and learn that several equal sums do not necessarily identify identical rows. Second example shows equal unweighted and linear sums with unequal squared-position sum. The third is identical. These are tiny invented examples only, not real records or missing-data inference.

## Authoring and architecture

JSON exact fields title/cases. Title trimmed printable 1–100. Each of 1–32 cases has id, before, after; unique id card- followed by1–2 ASCII digits. Both rows must have the same length2–8, every entry an integer0–5. All values required; no null, unknown, Boolean, float, expression, actual identifier or external data. Strict UTF-8 JSON ≤20KB; duplicate/unknown fields and malformed data held.

Authored complete row pair → exact original source fragment pin → explicit products at each position → sums and signed changes → independently checked native three-sum identities → plain worksheet and answer, source-bound report. Position i starts at1. For each card x calculate x, i×x and i²×x; sum the three columns independently. Compare after minus before for each column and each position. Return equality flags for each sum and separate literal identical-row flag; no inference is made from matching sums. No search for undisclosed numbers or arithmetic reconstruction, optimization or rankings. Both original rows are retained in the report by position.

## CLI, output and recovery

review SOURCE prints report JSON read-only; build SOURCE OUTPUT creates new exclusive local ZIP; verify SOURCE PACKET regenerates full bytes from exact independently retained source and checks equality. Files source.json exact authored bytes, report.json per-position terms, sums and changes, worksheet.txt blank prompts, answer-key.txt exact solutions, manifest.json payload hashes. Inert plain text/JSON only, no active document, actual printing or network. Never overwrite existing outputs; source unchanged. Copy source and choose fresh output for revisions; keep trusted source externally for replay. Exit0 success, exit2 held malformed source, existing output, symlink/nonregular input or replay mismatch. Hashes identify bytes, not authentication. Same compression runtime required for byte-exact archive. 

## Qualification and rights

    sha256sum -c SHA256SUMS
    python -OB -m unittest -v
    python -OB package.py fresh.zip

Native actual CLI and 6,561 independent complete four-card row comparisons, exact complete-column sums and signed differences, equal-sum distinct rows, invalid/missing entries, rehashed packet and optimized nonregular/omission manifest guards. Original CountRecover and ATHOSResearch02 unchanged; only exact elementary three weighted-sum function, original MIT/NOTICE and canonical added-work license retained. No original recovery program/fixtures/whole parent. See PROVENANCE.md. Private candidate.
