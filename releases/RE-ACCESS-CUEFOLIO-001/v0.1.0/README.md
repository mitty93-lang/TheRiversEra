# CueFolio Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Purpose

A complete offline classroom text-caption rehearsal, extending the original CuePace readability audit into a before/after authoring workflow. An educator writes fictional words once, specifies the line breaks and hypothetical reading intervals in two versions, and produces a portable review packet comparing how those same words meet the selected reading criteria. The original words, cue identities, source bytes and output versions are retained. No recordings, actual transcripts, media acquisition, audio synthesis or real-person inputs are needed or supported. This is an educational authoring tool, not media synchronization, speech recognition or accessibility certification.

## Quick start

Extract the source ZIP to a writable directory. Python 3.10 or later, standard library only; on Windows use py -3 in place of python. No network, service or account.

    python -B studio.py review examples/lesson.json
    python -B studio.py build examples/lesson.json garden-packet.zip
    python -B studio.py verify examples/lesson.json garden-packet.zip

The example has two short invented garden captions. The original hypothetical reading arrangement has a crowded line, excessive reading rate, and an overlap. The revised explicitly set line breaks and intervals resolve all five individual findings while preserving every word in both cues. The packet contains original.vtt and revised.vtt (plain text), reader.md, detailed report.json, exact source.json and manifest.json. Open the VTT in a text editor; it is a text exercise, not a supplied video or audio file.

## Author a lesson

Copy examples/lesson.json to a new source name and edit the fictional title, criteria and cues. Write a word list once for each stable cue ID. Original and revised each specify start_ms and end_ms in integral milliseconds and breaks, a list of strictly increasing word counts after which to start a new line. For six words, breaks [3] gives two three-word lines; [] gives one line. The same word list is used to author both. Neither version rewrites it. The teacher chooses the intervals and breaks explicitly; the tool does not infer speech timing or create media. This produces an ordinary before/after authored text artifact, not an audit alone.

Input is strict UTF-8 JSON <=150000 bytes; duplicate fields, nonfinite values, unknown fields, markup characters < > &, cue delimiters, whitespace inside individual words, nonprintable controls and invalid IDs or time ranges are rejected. A title is printable trimmed 1–100 characters. Cue IDs are unique lowercase ASCII letter followed by letters, digits and hyphens, up to 32 characters. 1–80 cues, each 1–80 words up to 80 printable code points. Each edition's start must not decrease across the input ordering, but overlap is a reported educational finding. Times are bounded from zero to 3600000 ms, end strictly later. At most seven line breaks, no repeated or empty segments. Cues cannot be reordered or removed on only one side.

Criteria fields: wpm 1–500, max_cpl 1–120 Unicode code points, max_lines 1–8, min_ms 0–60000, max_ms 1–60000, minimum no greater than maximum. These are chosen exercise thresholds, not a universal accessibility standard. The original CuePace counts visible Unicode words using its own documented token rules, which can differ from the input's literal word count for punctuation-rich text. Literal words are reproduced byte-for-byte as supplied, separated by spaces and the specified breaks; native audit normalization affects only measurement.

## Report and interpretation

The native original parser and audit inspect the two generated VTT versions separately, under the same criteria. The JSON records total coverage, summed duration, peak reading rate, overlap and per-cue rule findings. A stable cue ID maps each native finding back to its source. The comparison separates resolved, remaining and newly introduced rules; a changed interval or layout can improve one criterion and worsen another. A report with findings is still a completed exercise, exit 0. Inspect the two VTTs alongside reader.md and report.json. Never treat absence of findings as evidence of real playback, readability for a particular learner, or WCAG conformance.

## Preservation, handoff and recovery

Build creates a fresh packet only; it refuses an existing output, symlink or bad parent. Review prints the detailed report. Verify reconstructs the exact canonical packet from the independently held source JSON and rejects any difference, including a file or manifest rehashed after changing it. Keep the original lesson in a trusted local location. Version by copying the original and using a new packet name. No hidden cache, database, network or actual media. The packet stores exact source bytes, native manifest pin, per-file SHA-256 and deterministic ZIP metadata. Check the archive against trusted source and package digests; a hash alone is not provenance against a party controlling both copies. Invalid input, missing source or altered packet returns exit 2 and does not write output.

## Tests and reproducibility

    sha256sum -c SHA256SUMS
    python -B -m unittest -v
    (cd upstream && python -B -m unittest -v)
    python -OB package.py fresh.zip

Five integrated tests include native CLI, independent 432 fictional pacing/layout comparisons, text injection and break rejects, source preservation, altered-packet replay and optimized missing-entrypoint rejection. Eleven original CuePace tests remain unchanged. The source packager uses an explicit, complete independent allowlist, original native file digests and pinned canonical attribution, rejects symlink members and stale/extra/missing manifest entries, fixes deterministic ZIP metadata and refuses overwrite. Rebuild uses the same Python compression library. This package is a private release candidate.

## Provenance and rights

Original RE-ACCESS-003 CuePace v0.1.0 source is preserved in upstream/. See PROVENANCE.md and original LICENSE/NOTICE. Added original Synthicsoft first-party work is covered by LICENSE-SYNTHICSOFT-ATTRIBUTION. No external content or private personal data is included.
