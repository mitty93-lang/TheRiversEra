# ATHOS BandEquation Cards v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Purpose

An offline elementary classroom rational substitution exercise. A teacher authors a tiny signed equation table with three possible product terms per row and one or more explicit candidate number vectors. Learners substitute each candidate and identify exact matching and nonmatching rows. Focus is signed multiplication, summation and equality, not solving equations or selecting a best answer. No actual data, physical equations, engineering, control, optimization, prediction, network, model or operational use. Distinct from MatrixRelations' rank, inverse and solving, and from RootCards' polynomial roots. Original TriBandProof supplies only an exact ordinary residual arithmetic expression, not a solver or dominance test.

## Install and run

Extract to a writable local folder. Python 3.10+ standard library; Windows use py -3. No dependency, network or account.

    python -B studio.py review examples/lesson.json
    python -B studio.py build examples/lesson.json lesson.zip
    python -B studio.py verify examples/lesson.json lesson.zip

Extract the packet, use worksheet.txt alone for learner exercise and answer-key.txt for teacher. The sample has three invented rows: middle coefficients 3,0,-2; neighbors [-1,2] and [1,-1]; declared right side [5,-4,-2]. Candidate [1,2,3] gives exact left values [5,-4,-2] and matches all. Candidate [2,1,3] gives [7,-5,-4] and signed differences [2,-1,-2], matching none. Third candidate uses explicit fractions. No unknown values inferred.

## Authoring

JSON exact root fields title, lower, diagonal, upper, rhs, candidates. Title trimmed printable1–100. diagonal has 2–6 entries; lower/upper each one fewer; rhs same length. candidates 1–4 unique id/values objects, id card- followed by1–2 ASCII digits, values same row count. Every coefficient/coordinate/target is an integer −12..12 or quoted signed integer/fraction with numerator at most3 digits and positive denominator 1..999, absolute magnitude ≤12. Booleans, floats, expressions and physical units rejected. Zero diagonal/all-zero examples valid; no solvability tests. Strict UTF-8 JSON ≤16KB, no duplicate/extra fields or malformed input. Use invented rational numbers only.

## Architecture and method

Authored table → exact source excerpt verification → exact Fraction products and signed sum per row → compare against declared right side → equality list, separate worksheet/key and digest-pinned output. For each row j, multiply left-neighbor coordinate by lower coefficient if it exists, current coordinate by diagonal coefficient and right-neighbor coordinate by upper coefficient if it exists; missing neighbor terms equal zero. Add three signed terms, subtract declared RHS, record exact signed difference and equality. The largest absolute difference is also reported for checking against the verbatim original residual expression. No ranking, choosing or optimizing candidates, solving unknowns, inference or changes to source. Each candidate independently evaluated as authored.

## CLI, output and recovery

review SOURCE prints report JSON read-only; build SOURCE OUTPUT creates a fresh exclusive local ZIP; verify SOURCE PACKET regenerates the entire archive from independently held exact source and rejects every altered byte. Files source.json exact source, report.json exact coefficients, all candidate terms and equality lists, worksheet.txt blank prompts, answer-key.txt solutions, manifest.json payload digests. Outputs are literal plain text/JSON; no rendered active document, external navigation, files changed automatically, network or actual printing. Keep trusted original source; copy to a new source/output path to revise. Exit0 successful, exit2 malformed input, nonregular source, occupied/missing output parent or mismatched transport. Digest proves exact bytes, not signer identity. Same compression library/runtime for repeatable builds.

## Qualification and rights

    sha256sum -c SHA256SUMS
    python -OB -m unittest -v
    python -OB package.py fresh.zip

Native actual CLI, 1,440 independently calculated dense row products across 180 invented tables and 360 candidate vectors, exact fractions, signed and zero coefficients, malformed and literal controls, altered/rehashed archive and optimized manifest guards. Exact deterministic package of mandatory source inventory. Original TriBandProof v0.1.0 unchanged; only pure residual expression retained with original MIT and NOTICE, no unrelated parent program. Canonical additional-work license and exact source provenance in PROVENANCE.md. Private candidate.
