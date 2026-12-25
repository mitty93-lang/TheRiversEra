# ATHOS DeltaBalance Cards v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Purpose and users

An offline elementary mathematics worksheet for signed integer subtraction, positive and negative changes, absolute magnitudes and exact rational means. A teacher authors two complete tiny invented number rows. Learners compare each matching position, determine sign, add positive and negative-magnitude terms, and distinguish signed total zero from all positions unchanged. No actual observations, measurement, scoring, statistics inference, significance test, randomization, real people, financial or physical application, prediction, optimization, network, model or external operations. Unlike CenterShift centered deviation/variance, SpanCards extrema, MomentCards position-weighted sums or ShareCards part-to-whole fractions, this is paired signed subtraction and cancellation only. Original PairShift contributes only ordinary signed arithmetic fragments, not its randomization test.

## Install and quickstart

Extract locally to writable folder; Python 3.10+ standard library. Windows substitute py -3. No dependencies/account/network.

    python -B studio.py review examples/lesson.json
    python -B studio.py build examples/lesson.json lesson.zip
    python -B studio.py verify examples/lesson.json lesson.zip

Extract resulting packet. Use worksheet.txt separately for learners and answer-key.txt for teacher. Example before [1,0,-2,2] after [3,-2,-2,2], differences [2,-2,0,0]; positive sum2 and negative magnitude sum2, signed total0, absolute total4, signed mean0. Despite signed total0, some positions changed. Second example [-1,2,0]→[2,1,1] gives [3,-1,1], signed total3, absolute total5 and exact mean1. Third example all positions unchanged. Only invented signed integer arithmetic.

## Authoring and architecture

UTF-8 JSON exact title, cases. Title trimmed printable1–100. Cases1–32, each exact id/before/after, unique id card- followed by1–2 ASCII digits, equal row lengths1–8; every integer −12 through12 inclusive. No Boolean, floats, missing/unknown value, expressions, units or actual records. Strict JSON ≤16KB, duplicate/extra fields and malformed data held.

Authored tiny signed rows → exact source pin → original integer difference → per-row sign/magnitude → original exact sum and rational mean → positive sum P, magnitude of negative sum N, zero positions → independently verify signed total=P−N=total_after−total_before and absolute total=P+N → worksheet/key + source-bound report. Position indices start1. Signed mean is exact Fraction signed total divided by row count, not an inference or statistical confidence. Zero total and all positions equal separate indicators. No optimization, recommendation or sign-randomization.

## CLI and output

review SOURCE prints exact JSON; build SOURCE OUTPUT makes new exclusive local ZIP; verify SOURCE PACKET regenerates exact complete bytes from independent trusted source and holds any difference. Outputs source.json original bytes, report.json individual differences, signs and totals, worksheet.txt unanswered exercise, answer-key.txt exact results, manifest.json payload hashes. Inert plain text/JSON only, no active format, actual printing, source modification or external actions. Keep original source trusted; new revisions use different source/output names. No DB/service. Exit0 successful, exit2 invalid source, nonregular input, occupied/missing destination or mismatch. Digests identify bytes, not authentication. Same runtime/compression library required for deterministic archive.

## Qualification and source rights

    sha256sum -c SHA256SUMS
    python -OB -m unittest -v
    python -OB package.py fresh.zip

Native CLI and 15,625 independent complete signed-row pair references across 46,875 position differences, exact sign/magnitude, cancellation and mean, malformed/literal controls, rehashed packet and optimized manifest directory/symlink/omission guards. Original PairShift and ATHOSResearch04 remain unchanged; only exact elementary validation/subtraction/sum/mean fragments retained with original MIT/NOTICE. Canonical added-work license and exact source provenance in PROVENANCE.md. Private candidate.
