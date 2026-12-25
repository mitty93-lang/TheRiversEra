# GrayStep Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Purpose and users

A local, offline classroom worksheet authoring and exact answer-key product for teachers of fractions, numerical encoding and rounding. Students explore how an invented finite grid changes when its numerical range is reduced. GrayStep generates binary P5 examples from numbers supplied by the teacher and checks their exact stored samples with the original GrayLedger parser. It is not an image acquisition, enhancement, recognition, vision model, physical calibration or processing pipeline for actual photographs. Only invented grids are accepted; do not submit actual images or personal records. Unlike ToneGrid's arrangement/frequency comparison, this exercises alternative rounding conventions and normalized fraction error at multiple explicitly chosen scales.

## Install and quickstart

Extract to a writable local folder. Python 3.10+ standard library only; Windows users can replace python by py -3. No account, network, external dependencies or service.

    python -B studio.py review examples/lesson.json
    python -B studio.py build examples/lesson.json lesson.zip
    python -B studio.py verify examples/lesson.json lesson.zip

Extract the resulting classroom packet locally. Open worksheet.html in a local browser or print it separately; answers are in answer-key.html; report.json supplies exact rational values and original native audits. No actual printing occurs automatically. PGM files are generated synthetic numeric representations, not camera input; they are independently auditable with the local original parser (for example, python -B upstream/grayledger.py source-grid.pgm after extraction). Keep the original lesson JSON independently for later replay.

## Author a lesson

JSON exact fields: title (trimmed printable 1–100 characters); maxval (integer 1..65535); rows (rectangular 1..8 rows and columns, integers 0..maxval; no booleans); target_maxvals (1–4 unique integers from 1 through maxval). Input is bounded at 20,000 bytes; extra fields, duplicate JSON keys, invalid Unicode/JSON, ragged grids, duplicates, invalid numbers and overrange samples are rejected. No input PGM is accepted by the new workflow. The example is a 2×4 grid with maximum 1023, target maxima 3,15,255,1023: it covers zero, tiny value, near-boundary, middle and maximum examples. A target equal to source yields every cell exactly unchanged.

## Method and architecture

Lesson JSON → validation → exact original P5 source audit → independently calculated integer rounding of each value at each declared target → P5 audit of each result → separate student worksheet and teacher key → exact source-bound packet. Floor uses integer division of sample × target maximum by source maximum. Nearest-half-up rounds exact ties upward; it uses integer arithmetic, not float. For source maximum S, source number x, mapped result y at target maximum T, normalized signed difference is y/T − x/S. Every difference, mean absolute difference and maximum absolute difference is an exact rational in report.json. Positive and negative differences denote numerical over/under representation only, not perceived brightness; no gamma, color, image quality or physical precision claims. Original GrayLedger reports actual storage byte depth, exact mean, endpoint counts, 16 histogram bins and raster digest. At source 1023 and target 3 the value 512 rounds to 1 by floor and 2 by nearest, with respective signed normalized differences -57/341 and 170/1023 (exact rational arithmetic). Target 1023 preserves all eight source cells.

## User commands and output

review SOURCE prints report JSON without creating an artifact. build SOURCE OUTPUT writes a fresh bounded deterministic ZIP; refuses existing paths, missing parents and links. verify SOURCE PACKET reads and regenerates all bytes; any changed or rehashed file, missing, altered or surplus path, archive trailer or metadata changes causes exit 2. Success exits 0. All input bytes are retained verbatim in source.json. Packet includes source-grid.pgm, each target-RULE.pgm, worksheet.html (blank answers), answer-key.html, report.json and manifest.json. Titles are escaped before static HTML; no scripts or external resource links are generated. HTML tables have captions and row labels; no visual-only information. Browser/assistive technology conformance has not been independently tested. Source grids, outputs and worksheet may be versioned by copying lesson JSON and assigning a new fresh filename; there is no database, background process or automatic transmission. Keep independently trusted source bytes for integrity; the digest is not an authenticity signature.

## Troubleshooting and reproducible qualification

Exit 2 explains held invalid input or mismatched packet; correct the lesson or choose a new output path. Do not overwrite the independent source. Python 3.10+ required. Restricted folders may prevent writing; choose an ordinary writable directory explicitly. For rebuilding same compression library is required.

    sha256sum -c SHA256SUMS
    python -B -m unittest -v
    (cd upstream && python -B -m unittest -v)
    python -OB package.py rebuilt.zip

The packager requires exactly the declared mandatory distribution inventory, original manifest and canonical license pins; no symlink members, omission or digest change. The content of original GrayLedger v0.1.0 remains unmodified. Native and added tests cover actual CLI replay, range and malformed controls, 9,200 independent exact floor and nearest-reference comparisons, 8/16-bit storage, tamper and omission rejection. No public release in this candidate.

## Sources and rights

Original RE-ARCHIVE-PGM-001 GrayLedger v0.1.0 source and MIT/NOTICE preserved in upstream/. New work uses the canonical first-party attribution license. See PROVENANCE.md for immutable source and exact original hashes. No real image or actual student dataset supplied.
