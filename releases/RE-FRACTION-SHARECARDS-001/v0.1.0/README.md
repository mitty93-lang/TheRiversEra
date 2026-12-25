# ShareCards Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Purpose and intended users

An elementary offline classroom worksheet for teachers introducing part-to-whole fractions. Teachers author two complete invented paper-card count rows. Learners compute totals, exact fractions at matching positions, signed changes in fractions and cross-products that establish equality. Two rows can differ in total and count yet preserve every part-to-whole proportion; equal totals do not imply equal proportions. No real data, allocation, ranking, financial calculation, chemical or physical proportion, engineering, optimization, network, model or external operations. Unlike ColorCount combinatorial enumeration, CenterShift mean/variance or MomentCards position-weighted sums, this is a direct comparison of the same ordered fictional categories by exact normalized fractions. Original FractionBasis contributes only a single ordinary rational division expression; its physical composition program is absent.

## Installation and quickstart

Extract into writable local folder. Python 3.10+ standard library; Windows may use py -3. No dependencies, account or network.

    python -B studio.py review examples/lesson.json
    python -B studio.py build examples/lesson.json lesson.zip
    python -B studio.py verify examples/lesson.json lesson.zip

Extract the output packet, open worksheet.txt separately for learners and answer-key.txt for teacher. Example before [1,2,0] and after [3,6,0] totals 3 and9; exact shares [1/3,2/3,0] in both, same_proportions true despite unequal counts/totals. Before [2,1,1] and after [1,2,1] totals4 in both, signed share changes [−1/4,1/4,0]. Third example preserves a zero count but changes nonzero shares. All examples invented teaching numbers only.

## Authoring

Strict UTF-8 JSON root exact title, cases. Title trimmed printable1–100. Cases1–32, each exact id/before/after; unique id card- followed by1–2 ASCII digits. Each row same length2–6 and every item integer0–12, positive sum in each row. Zero entries allowed; an all-zero whole is invalid. No unknown, missing, Boolean, floats, units, arbitrary expressions, real data or external service. Input ≤16KB, duplicate/extra fields and malformed values held.

## Architecture and arithmetic

Authored two complete invented count rows → exact selected original expression and rights validation → integer sum for each row → exact Fraction division of corresponding count by its row sum → signed share differences and equality → independently compare the two cross-products count_first × total_second and count_second × total_first → check sums of shares equal1 and signed differences sum0 → source-bound report, plain worksheet and separate teacher key. Position starts1. Each row's shares are interpreted only within its own complete toy group. same_total, same_counts and same_proportions are independent flags. No inference of unspecified quantities, solving, allocation, scaling recommendation or physical interpretation.

## CLI, packet and recovery

review SOURCE prints report JSON without creating a packet; build SOURCE OUTPUT writes fresh exclusive local ZIP; verify SOURCE PACKET regenerates all bytes from independently retained exact source and rejects any changes. Files source.json original bytes, report.json per-position counts/shares/cross-products, equality flags and totals, worksheet.txt learner prompts, answer-key.txt exact solution, manifest.json payload hashes. Inert plain text/JSON; no active document, links, automatic printing or operational change. No DB/service. Keep trusted source and choose fresh paths for edits; no overwrite. Exit0 success; exit2 invalid input, nonregular source, occupied/missing output or replay mismatch. Hashes identify bytes, not person/authentication. Same runtime/compression library for byte-exact build.

## Qualification and rights

    sha256sum -c SHA256SUMS
    python -OB -m unittest -v
    python -OB package.py fresh.zip

Actual CLI and 3,969 exhaustive independent rational-share comparisons over 11,907 positions, zero and same/different proportion boundaries, malformed and literal text controls, altered/rehashed ZIP and optimized nonregular/omission manifest guards. Original FractionBasis remains unchanged. Only elementary division expression retained with original MIT/NOTICE and exact canonical license, no original physical composition code or other material. See PROVENANCE.md. Private candidate.
