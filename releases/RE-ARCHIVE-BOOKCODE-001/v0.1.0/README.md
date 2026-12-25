# BookCode Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. The Rivers Era archival transcription education programme.

Create a complete fictional classroom worksheet that teaches how check digits expose some transcription errors and why missing digits may be ambiguous. An author declares one or two question-mark placeholders in compact practice tokens shaped like ISBN-10 or ISBN-13. The app produces printable text prompts and a separate answer key listing replacement tuples only, not completed identifiers, with a precise count of zero, one or multiple mathematically valid possibilities. The original BookIDReview validates saved identifiers and groups equivalent forms; BookCode is a distinct authoring and teaching exercise about missing character uncertainty, not catalog review, real-world identifier issuance, registration, ownership or lookup.

All inputs invented classroom practice tokens; no actual book records or external catalogs. Checksum agreement alone proves no real identifier exists or is assigned. No personal data, spreadsheet, operation or network.

## Start

Extract to a writable local folder. Python 3.10+ standard library only.

    python -B bookcode.py build EXAMPLE.json lesson.zip
    python -B bookcode.py verify EXAMPLE.json lesson.zip ACTUAL_SHA256

Use the digest printed by build. Extract lesson.zip. Give worksheet.txt separately as the exercise; keep answer-key.txt for self-checking. The source, detailed report and digest manifest accompany the packet. Included example EXAMPLE-PACKET.zip SHA-256 cc9ae2dd6a4c2f1be8b7f6750af77453c22a240212d46744d9bad9db6923f685. The exercise contains four invented masks: one missing terminal character in a ten- and thirteen-character practice code, two masked positions in each format. The respective valid replacement tuple counts are 1, 1, 10 and 10. A single missing interior digit in a ten-character mask can have zero solutions when the mathematical candidate is X but that character is permitted only in the final position.

## Author a lesson

    {"schema":"rivers.bookcode.lesson.v1","cases":[{"id":"case-example","mask":"123456789?"}]}

Save as toy.json. Build toy.json toy.zip. Root exactly schema,cases; schema rivers.bookcode.lesson.v1. 1–24 case objects with exact id,mask. Unique case- IDs followed by a lowercase letter and up to 29 lowercase letters/digits/hyphens. Mask must have exactly one or two ASCII question marks, either compact length10 with ASCII digits in first nine positions and digits/X in terminal position, or compact length13 with fixed literal 978/979 prefix and remaining ASCII digits or question marks. Question marks cannot be in the three-digit thirteen-character prefix. No spaces/hyphens, Unicode digits, unknown fields, duplicate JSON keys or malformed input. Strict UTF-8 <=32 KiB. Masks are abstract invented classroom strings, not an invitation to infer actual registration.

## Method and answer key

A ten-character practice token uses the original native BookIDReview weighted checksum: multiply consecutive values by 10 through 1, interpreting X as 10 only in the final position; the sum must be divisible by 11. A thirteen-character practice token uses alternating weights 1 and 3; the sum must be divisible by 10. For each masked position the possible alphabet is digits 0–9, plus X only at the ten-character terminal position. The app checks the finite Cartesian product of at most two masked alphabets using the exact preserved native BookIDReview validator. A result with zero matches is no solution; one unique; several ambiguous. Positions are one-based. Output replacement tuples are ordered by alphabet and do not print complete practice identifiers. Source masks stay in worksheet and report.

Build writes a deterministic local ZIP with exact lesson.json, worksheet.txt, answer-key.txt, report.json (source/current/native digests and all exact tuple outcomes), and manifest.json (exact payload hashes). The answer key is a separate plain-text document for teaching use. Verify requires the separately retained trusted digest and original lesson, regenerates complete packet and compares bytes. Even altered/re-pinned output fails replay. A digest is integrity evidence, not a signature. Build exclusively creates fresh .zip, verify reads a regular file <=1 MiB, exit 0 success/2 malformed, file or replay error. No external transmission.

## Qualification and rights

    python -B -m unittest -v
    (cd upstream && python -B -m unittest -v)
    sha256sum -c SHA256SUMS
    python -OB package.py NEW.zip

Five integrated and four unchanged original tests. Independent literal weighted-sum reference checks all 275 one-/two-mask combinations of five practice templates, plus explicit impossible interior-digit case; exact worksheet/answer-key packet, native CLI replay, repinned altered packet denial, no overwrite, malformed mask and optimized missing-entry guard. Complete original BookIDReview source recovered and original package rebuilt matching exact published digest. No real catalog record, identifier assignment or registration claim.

See PROVENANCE.md, NOTICE, MIT LICENSE and canonical LICENSE-SYNTHICSOFT-ATTRIBUTION.
