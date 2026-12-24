# ToneGrid Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. The Rivers Era, media and publication checks educational programme.

ToneGrid is an offline classroom worksheet about the difference between an exact stored-code distribution, a coarse histogram and the arrangement of numbers. Supply two small invented integer tables with the same dimensions and code limit. The report compares their 16-bin histograms, exact frequency maps, cell arrangement, row and column sums, horizontal and vertical neighboring difference sums and individual changed positions. It demonstrates why summary statistics cannot establish equality of all stored data. No real images, visual recognition, surveillance, geospatial data, device control, or physical photometric inference are involved. The tables are abstract fictional numbers only.

GrayLedger audits one binary PGM grayscale file and reports sample statistics. ToneGrid provides a distinct comparative lesson: author two number tables and inspect which statistics agree, which disagree and why. It reuses exact native GrayLedger logic solely via a generated in-memory fixture of the invented table values; no external image is opened or rendered by this workflow. ContrastWeave addresses abstract color contrast and PixelUnits addresses archived measurement scaling, neither of which is this stored-code distribution comparison.

## Start

Extract into a writable local folder. Python 3.10+ standard library only. No service or account.

    python -B tonegrid.py study EXAMPLE.json report.json
    python -B tonegrid.py verify report.json ACTUAL_SHA256

Use the exact digest printed by study. Open report.json in a text editor or JSON viewer. The supplied EXAMPLE-REPORT.json has SHA-256 e0aa29e071632a8e19545a8d489ffd2fed57c0e146756038633580eef4b9545f. Use fresh filenames.

The three lesson cases demonstrate different equivalences:
- case-arrangement: [0,0;15,15] and [0,15;0,15] have identical exact frequencies and coarse histograms, but two positions differ and directional neighbor sums change.
- case-coarse: distinct values [1,2;17,18] and [3,4;19,20] at maxval 255 fall in identical coarse bins, but exact frequencies and every position differ.
- case-depth: identical tables contain 0, 256, 32768 and 65535 at maxval 65535; two-byte stored values are retained exactly and every comparison agrees.

## Create a worksheet

    {"schema":"rivers.tonegrid.lesson.v1","cases":[{"id":"case-toy","maxval":15,"left":[[0,1]],"right":[[1,0]]}]}

Save as toy.json and run study toy.json toy-report.json. Both tables have one zero and one one, but their arrangements differ in both positions. Root fields exactly schema,cases. 1–8 cases. Each case exactly id,maxval,left,right. Unique id case- followed by a lowercase letter and up to 29 lowercase letters/digits/hyphens. Each table 1–8 rows and 1–8 columns, equal dimensions, rectangular, integer values from 0 to declared integer maxval 1–65535. Floats, booleans, negative/over-limit codes, ragged/different dimensions, missing/extra fields, duplicate JSON fields and malformed input reject. Strict UTF-8 <=32 KiB. Only invented classroom numerical tables.

## Meaning of the report

The exact frequency map counts how often each stored integer occurs; the 16-bin native GrayLedger histogram maps each v to floor(16v/(maxval+1)). A coarse histogram can agree even if exact frequencies differ. An exact frequency map can agree even if the position arrangement differs. Equality of arrangements means every corresponding stored code is equal. Every unequal cell has one-based row/column, original values and signed right-minus-left difference. The overall absolute-difference sum adds absolute values of these differences. Row sums and column sums are direct integer sums; horizontal and vertical neighbor sums separately add absolute differences between successive values in each row and each column, without wrapping or normalization. These are toy stored-code arithmetic, not perceptual metrics or an image-recognition algorithm.

The preserved GrayLedger engine is independently applied to synthetic in-memory binary P5 data for each invented table, choosing one-byte samples at maxval <256 and two-byte big-endian samples otherwise. Native width, height, stored range, mean, sample counts, 16-bin histogram and raster digest are retained; the worksheet independently checks mean and sample bin total. The report also retains exact fixture-byte digest; no fixture is saved as an image. The new workflow does not use the original media fixture, which remains in the immutable archive for its original tests.

## Replay and local privacy

Canonical JSON includes exact lesson bytes in base64, its SHA-256, current and retained engine digests, both numeric tables and their computed comparisons. study exclusively creates a fresh report after complete validation. verify accepts a regular local report file <=1 MiB, checks its separately retained trusted digest and recomputes all results from the exact embedded source. A changed report with a newly computed transport digest still fails replay. A digest is an integrity reference, not a signature. No data is sent or shared; only invented numbers are intended. Exit 0 success, exit 2 invalid input, file or replay failure.

## Qualification and source rights

    python -B -m unittest -v
    (cd upstream && python -B -m unittest -v)
    sha256sum -c SHA256SUMS
    python -OB package.py NEW.zip

Five integrated and three unchanged original native tests. Every 2×2 binary pair (256 comparisons) independently checked using Counter and explicit coordinate-neighbor oracle, plus 180 additional depth/dimension cases spanning maxval 15, 255, 256, 65535. Exact lesson examples, malformed input, native CLI replay, repinned altered output and no overwrite, optimized mandatory-entry omission guard. Entire original GrayLedger source tree recovered and checksummed, original package rebuilt to published digest. No real visual-data or hardware qualification.

See PROVENANCE.md, NOTICE, MIT LICENSE, and canonical LICENSE-SYNTHICSOFT-ATTRIBUTION.
