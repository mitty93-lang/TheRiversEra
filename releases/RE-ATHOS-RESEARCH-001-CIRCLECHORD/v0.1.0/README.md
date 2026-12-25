# ATHOS CircleChord Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. The Rivers Era abstract mathematics education.

## Purpose

Create an exact classroom worksheet relating chords of a circle to their midpoint, squared length and squared distance from the center. Students can compare equal-length groups, identify diameters and inspect two exact identities: the midpoint radius is perpendicular to the chord (zero dot product), and squared center distance plus one quarter of squared chord length equals squared radius. This extends original CircleThrough's three-point circle and point classification with an explicit chord worksheet and portable replay. It is a pure abstract geometry activity using invented coordinates only.

## Install and use

Extract into a local writable directory. Python 3.10+; no external packages, network or account.

    python -B circlechord.py build EXAMPLE.json lesson.zip
    python -B circlechord.py verify EXAMPLE.json lesson.zip 32234e9e192bc59052d257f3300b0e49de86070f518670b889cb0907672762de

The first command prints the digest. For other lessons, supply their actual digest in the second command. Open worksheet.txt and report.json inside the ZIP. The example has radius squared 25, center (0,0). Diameter chord squared length 100 and midpoint distance zero. Upper and lower chords both have squared length 36 and center distance squared 16; quarter chord length squared 50 and center distance squared 25/2. All dot products zero. These results are exact rational numbers, not approximations.

## Author a lesson

    {"schema":"athos.circlechord.lesson.v1","title":"Circle lesson","points":[[1,0],[0,1],[-1,0]],"chords":[{"id":"top","endpoints":[[1,0],[0,1]]}]}

Save as new.json; build new.json new.zip. Root fields exactly schema, title, points, chords. UTF-8 JSON <=65536 bytes, unique keys. Title nonblank trimmed printable 1–120 characters. Three defining points, each two coordinates; original CircleThrough rejects collinear or repeated points. Coordinates exact bounded integers or quoted rational/decimal strings e.g. "-3/5", "0.25". Booleans and float JSON numbers rejected. Between 1 and 32 chords; each contains unique lowercase ID (letter then lowercase letters/digits/hyphens, max40) and two distinct coordinate pairs on the same circle. Off-circle endpoints reject rather than being adjusted. Chords may be given in either endpoint order.

## Method and files

Original exact CircleThrough finds the circle from its three defining points. New worksheet evaluates each endpoint against the exact squared radius, then calculates midpoint by averaging the endpoints; squared distances and dot product are exact fractions. Equal-length grouping is ordered by increasing squared length, with chord order retained within groups. A diameter is a chord whose midpoint equals center. No square root rounding or real-world interpretation.

Packet members:
- lesson.json: exact authored input bytes.
- report.json: schema, credit, title, input digest, center, squared radius, per-chord ID, endpoints, midpoint, squared length, squared center distance, orthogonality dot, radius identity, diameter flag; equal-length groups.
- worksheet.txt: printable plaintext of the same mathematical results.
- manifest.json: payload SHA-256s.

Build requires a fresh absent .zip path, exits 0 and prints SHA-256. Verify re-creates expected bytes from exact lesson source and checks independently supplied packet digest and full-byte equality. Altered/repinned packets fail. Malformed source, off-circle point, duplicate ID, occupied file or replay errors exit 2. Keep source and verified archive together; digest is not a signature. If an interrupted write leaves a file, use a fresh output name. No edits to original input or external writes.

## Qualification and rights

    python -B -m unittest -v
    (cd upstream && python -B -m unittest -v)
    sha256sum -c SHA256SUMS
    python -OB package.py new-distribution.zip

New tests independently derive 1,575 chord length results using rational parametrizations across 75 known circles, verify exact distance identity, diameter and equal-length examples, reject invalid endpoints, and verify real CLI replay. Original three tests include 2,430 exact circle cases. Full original archive and source retained and original rights preserved. Distribution is deterministic on same Python/compression runtime; complete fixed allowlist and original file pins enforced. See PROVENANCE.md, LICENSE, NOTICE and LICENSE-SYNTHICSOFT-ATTRIBUTION. Entirely educational abstract geometry.
