# PercentileCards Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. The Rivers Era abstract numerical education.

## Purpose

An offline classroom worksheet for sorting invented labeled number cards and calculating a declared fraction of their order under three different percentile definitions. Original QuantileBench compares type1, type7 and type8 exact results. PercentileCards adds stable named cards, several declared fractions in one exercise, explicit rank/interpolation witnesses and separate learner/answer output. This teaches why different formulas can yield different values without rounding. No actual survey, learner scores, financial or real-world data, inference, statistical recommendation or optimization.

## Run

Extract to writable directory. Python 3.10+ standard library, no account, network or dependencies.

    python -B percentilecards.py build EXAMPLE.json lesson.zip
    python -B percentilecards.py verify EXAMPLE.json lesson.zip dba525886d66af8365190c1f9f575d83c627b6f05f4bb3bf62eadc61d6eccc8d

For other sources use build's actual digest. Extract worksheet.txt separately and check answer-key.txt. Example invented cards 20,0,30,10 sort to 0,10,20,30. At declared fraction0.25, type1 result0, type7 15/2, type8 25/6. The report shows raw rank, selected lower/upper positions, values and exact interpolation fraction. No actual records.

## Author a lesson

    {"schema":"rivers.percentilecards.lesson.v1","title":"Invented numbers","cards":[{"id":"a","value":"2.5"},{"id":"b","value":"-1"},{"id":"c","value":"2.5"}],"probabilities":["0","0.25","0.5","1"]}

Save as practice.json, build practice.json practice.zip. Root exactly schema/title/cards/probabilities; strict UTF-8 JSON ≤64 KiB and unique keys. Title trimmed printable1–120 chars. 1–32 cards each exact id/value, unique lowercase letter-leading IDs max32, letters/digits/hyphens. Value quoted bounded decimal with optional sign, 1–12 digits and optional1–12 decimal digits, no fractions/exponents/float JSON/booleans; repeated numeric values allowed, original card order breaks ties in display only. Probabilities 1–32 distinct equivalent-check quoted decimals in [0,1]. All are invented decimal number cards, not actual measured values.

## Method

Sort exact values, with one-based rank positions. For n cards and p, type1 uses max(1,ceil(n*p)) and selects that order statistic (zero clamps to first). Type7 raw rank 1+(n−1)p. Type8 raw rank (n+1/3)p+1/3. Interpolated rank at or below1 uses first, at or above n uses last; outside limits are indicated as clamped. Within bounds use floor and ceiling rank positions and exact fractional part. The worksheet reports raw rank, lower and upper rank/value, fractional weight and result; all results must match exact original QuantileBench. Single-item and repeated-value cases are supported. No guessing, ranking people or selection of a preferred convention.

## Output and replay

- lesson.json exact authored source bytes.
- worksheet.txt invented card values and blank answer fields.
- answer-key.txt sorted cards and each method's raw rank, endpoints, fractional weight and result.
- report.json schema/title/credit/source SHA, sorted cards (one-based ranks), per-declared-fraction methods with raw rank, lower/upper ranks/values, interpolation fraction, result and clamp flag.
- manifest.json four payload hashes.

All text outputs are literal plain files, not renderable Markdown or HTML. Build and verify share 8 MiB cap checked before destination creation. Build requires fresh absent .zip, prints SHA and exits0. Verify takes independently saved digest and exact original source, recreates packet and compares all bytes; repinned alteration fails. Invalid source, overbound packet, occupied file or replay mismatch exit2. Overbound leaves no new destination. After interrupted write choose a fresh name. Keep source/digest together; hash is not a signature. No external use.

## Qualification and rights

    python -B -m unittest -v
    (cd upstream && python -B -m unittest -v)
    sha256sum -c SHA256SUMS
    python -OB package.py fresh.zip

Five integrated tests include 120 independent invented sequences and 2,520 exact method comparisons using interpolation of manually derived probability knots, actual CLI and repinned altered packet rejection, pre-output size guard and optimized absent/directory/exact-byte symlink/omission manifest guards. Six unchanged original tests. Complete original archive/source, original MIT and NOTICE retained; canonical additional attribution exact. Deterministic same-runtime ZIP with strict fixed inventory and original source pins. See PROVENANCE.md and exact licenses.
