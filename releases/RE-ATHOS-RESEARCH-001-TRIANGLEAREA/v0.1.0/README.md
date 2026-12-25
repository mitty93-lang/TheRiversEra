# ATHOS TriangleArea Cards v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Purpose and intended users

An offline elementary geometry lesson builder for invented dimensionless coordinate triangles. Teachers author three ordered rational vertices and several named point cards. Learners compute signed areas of three subtriangles, their normalized fractions, the signed area identity and point classification (interior, edge, vertex, outside). This distinguishes ordinary absolute area from oriented determinant area and shows why outside signed parts can cancel. Only abstract math; no actual geometry surveying, field values, physical engineering, motion, targeting, interpolation, control, optimization or real data. Distinct from CircleChord, RootCards and InterpProof, because the exercise concerns triangle area partition and orientation, not circle geometry or polynomial evaluation.

## Install and quickstart

Extract to writable local directory, Python 3.10+ standard library. Windows use py -3. No dependencies/accounts/network.

    python -B studio.py review examples/lesson.json
    python -B studio.py build examples/lesson.json lesson.zip
    python -B studio.py verify examples/lesson.json lesson.zip

Open worksheet.txt alone for learners; answer-key.txt shows exact rational values and report.json adds coordinate witnesses. Example A(0,0), B(6,0), C(0,4) has signed and absolute whole area 12 and counterclockwise order. P(2,1) yields fractions 5/12,1/3,1/4 and signed parts 5,4,3; sum12. P(3,2) lies on the opposite edge, origin is a vertex; P(6,4) is outside with signed parts -12,12,12 (sum12, absolute sum36). No actual point sensing or physical measurements.

## Author a lesson

JSON exact fields title, vertices, points. Title trimmed printable 1–100 characters; vertices exactly three [x,y] ordered coordinate pairs. Coordinates integers in [-20,20] or strings of signed integers or exact fractions with positive denominator 1–999; at most three numerator digits, absolute magnitude ≤20. No booleans, floats, expressions, symbolic input or external references. Points list 1–24 id/coordinate objects, unique point-0 through point-99 spellings of 1–2 digits. Degenerate collinear/duplicate vertices held. Strict UTF-8 JSON ≤20KB, unknown or duplicate fields, control characters, invalid rational and out-of-bound values held. Use invented coordinates only.

## Architecture and exact method

Authored rational coordinates → original exact source excerpt checks → native vector subtraction and two-dimensional determinant → whole oriented area D/2 → direct oriented subareas PBC, APC, ABP → divide by whole signed area → exact identity and classification → plain worksheet/answer and machine-readable report. All arithmetic uses fractions.Fraction. In authored clockwise order the signed areas reverse but normalized fractions are unchanged. Three fractions sum1, signed subareas sum whole. Point outside if any fraction negative, vertex when two zero and none negative, edge when one zero and none negative, otherwise interior. The absolute sum can exceed whole magnitude for outside points. No scalar field interpolation is included; original TriangleTransfer's elementary sub/cross functions only, exact MIT and NOTICE.

## Commands and output

review SOURCE prints structured JSON without making a packet; build SOURCE OUTPUT creates a new exclusive local ZIP; verify SOURCE PACKET regenerates exact bytes from independent source and checks equality read-only. Files: source.json original bytes, report.json credit, source/excerpt pins, exact whole/part areas, normalized fractions and classifications; worksheet.txt unanswered exercise; answer-key.txt exact rational solution; manifest.json payload digests. Plain text only, no scripts/markup execution, external navigation, automatic printing or filesystem scans. Keep trusted original lesson; copying to new lesson/output creates a new revision. No database, background process or external operation. Exit0 success, exit2 malformed source, degenerate triangle, missing output parent, existing output, symlink input or mismatched packet. Digests identify bytes rather than authenticating a person. Use same compression library/runtime for reproducible package.

## Qualification and provenance

    sha256sum -c SHA256SUMS
    python -OB -m unittest -v
    python -OB package.py rebuilt.zip

Native actual CLI build/replay, exact fraction area relations, 918 independently authored weight combinations/permuted orientations across axis-aligned, translated and rational oblique triangles, invalid coordinates and degenerate inputs, re-pinned archive and optimized root manifest symlink/omission controls. Mandatory source manifest and deterministic archive build. Original TriangleTransfer v0.1.0 remains unchanged and its exact two elementary functions are retained with MIT/NOTICE; no unrelated original code or data. Original source and canonical first-party attribution are documented in PROVENANCE.md. Private candidate.
