# ATHOS RatioOrder Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. The Rivers Era abstract projective arithmetic education.

## Purpose

Teach how rearranging a quartet of distinct invented number-line symbols changes an exact cross-ratio. The original CrossRatioWitness compares two ordered quartets. RatioOrder gives a complete finite classroom exercise for a single quartet: all 24 labeled permutations, grouped by equal exact ratios, with separate printable worksheet and answer key. A generic quartet yields six values; a harmonic example yields three. No coordinate transform is fitted or reconstructed; no measured geometry, device, targeting, physical or operational data.

## Run

Extract to a writable local directory. Python 3.10+ standard library only. No account, dependencies or network.

    python -B ratioorder.py build EXAMPLE.json lesson.zip
    python -B ratioorder.py verify EXAMPLE.json lesson.zip 381ff124d471c7063ecd9ef181c0b163e0e948fe7c879e982a2c4483463c8fbd

For other sources, use the digest printed by build. Extract worksheet.txt separately for the learner and answer-key.txt for checking. Original slots are labeled a,b,c,d in their supplied order. Example [0,1,2,3] has base ratio 4/3 and six distinct values, each appearing four times. [0,1,2,"inf"] has base ratio2 and three distinct ratios -1,1/2,2, each appearing eight times. A third case uses exact fractions.

## Author a lesson

    {"schema":"athos.ratioorder.lesson.v1","title":"Invented quartet","cases":[{"id":"practice","points":[0,1,2,3]}]}

Save as practice.json, build practice.json practice.zip. Exact root fields schema/title/cases, strict UTF-8 JSON ≤64 KiB, unique fields. Title trimmed printable 1–120 characters. 1–16 cases; each exactly id/points with unique lowercase letter-leading ID (letters/digits/hyphens max40), four distinct point values. Integer with absolute value <10^24, quoted decimal/rational up to40 chars, or literal string "inf" for one formal point at infinity. Booleans/floats, repeated equivalent values, malformed input, multiple infinity points reject. The symbol inf represents the mathematical projective line only.

## Method

For four finite symbols a,b,c,d, the convention is [(a-c)(b-d)]/[(a-d)(b-c)]. The unchanged native CrossRatioWitness handles the formal infinity symbol through homogeneous determinant arithmetic. For each of the 24 slot orders, evaluate the exact native ratio and group identical fractions. With base ratio lambda, the six candidate forms are lambda, 1/lambda, 1-lambda, 1/(1-lambda), lambda/(lambda-1), (lambda-1)/lambda. Some forms may coincide. The worksheet checks agreement of that set with every permutation result. Each group is sorted by numerical ratio; orders appear lexically. No use of point transformations or real coordinate frames. Pure arithmetic experiment.

## Output and replay

- lesson.json exact authored source bytes.
- worksheet.txt problem statements with blank answer slots for all24 orders.
- answer-key.txt exact groups and frequencies.
- report.json author credit, source SHA, cases with original points, base ratio, distinct group count and groups containing ratio/count/order labels.
- manifest.json SHA256 of four payloads.

Build and verify share an 8 MiB packet cap; packet size checked before opening destination. Build requires a fresh absent ZIP, prints SHA and exits0. Verify takes independently retained digest and exact original lesson, recreates packet and compares complete bytes; altered/repinned packet rejects. Bad source, occupied file, size bound or replay mismatch exits2. Oversized packet leaves no destination. Incomplete interrupted writes should be discarded and rebuilt to a fresh name. Keep original input and trusted packet together. Digest is not a signature. No external action.

## Tests and rights

    python -B -m unittest -v
    (cd upstream && python -B -m unittest -v)
    sha256sum -c SHA256SUMS
    python -OB package.py fresh.zip

Five integrated tests, including 126 independently enumerated integer quartets and 3,024 direct finite formula permutation comparisons; generic/harmonic/infinite examples, invalid input, real CLI replay, amended/re-pinned packet and output-bound rejection. Three unchanged original tests include original 200 generated projectivity cases; these are abstract mathematical reference checks only. Complete original archive and source preserved, MIT and notices exact. Fixed independently pinned package inventory, regular nonsymlink manifest requirement, optimized absent/directory/symlink/omission guards and same-runtime deterministic ZIP. See PROVENANCE.md and canonical LICENSE-SYNTHICSOFT-ATTRIBUTION.
