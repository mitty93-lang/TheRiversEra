# ATHOS SumTiles Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. The Rivers Era abstract finite arithmetic education.

## Purpose

A classroom number-card exercise for learning how repeated numeric values can correspond to distinct labeled tuples. Supply two to four invented piles of labeled integer tiles. The lesson lists each pile separately; the answer key groups all tuples formed by one tile from each pile by their sum, reports exact multiplicities and fractions of all labeled tuples, and checks the aggregate fractions against original MassConvolution. Unlike the earlier native full distribution from weighted outcome terms, this worksheet begins with literal labels, makes every tuple witness explicit, and verifies the native result from exact counts. No random execution, real events, betting, decisions, applied optimization, physical quantities or actual data.

## Run

Extract to writable local directory. Python 3.10+ standard library only; no account, network or external dependency.

    python -B sumtiles.py build EXAMPLE.json lesson.zip
    python -B sumtiles.py verify EXAMPLE.json lesson.zip 954bb4c297696ef43adea5daa5326e653e1e173eb6319ab8c5f2d0f29b83d9e9

Use actual build digest for different lessons. Extract worksheet.txt separately for the learner and answer-key.txt for review. The example has three piles of sizes3,2,2, yielding12 labeled tuples. The first pile has two differently labeled tiles both valued1; those stay distinct. Exact mean of all labeled sums is5/6 and squared-spread/variance77/36. The answer key lists every tuple, grouped by integer sum.

## Author a lesson

    {"schema":"athos.sumtiles.lesson.v1","title":"Invented number cards","piles":[{"id":"left","tiles":[{"id":"a","value":-1},{"id":"b","value":1}]},{"id":"right","tiles":[{"id":"a","value":0},{"id":"b","value":2}]}]}

Save as practice.json; build practice.json practice.zip. Exact root fields schema/title/piles; strict UTF-8 JSON max64 KiB, unique keys. Title trimmed printable1–120 chars. 2–4 named piles, each exact id/tiles, unique pile ID, lowercase letter then lowercase letters/digits/hyphens max32. 1–6 tiles in each pile, exact id/value, unique tile IDs within a pile. Labels can repeat across different piles because ordered position identifies the pile. Value integer -20…20; booleans and floats reject. These are invented symbolic card numbers only. No actual observation or random event.

## Method

Enumerate the finite Cartesian product of the authored tile lists. Count each labeled tuple once, even if its values equal another tuple. Sum its integer entries, then group tuples by ascending sum. Fraction of tuples in a group is exact count divided by total. The native MassConvolution checks the same distribution using each pile's fraction of labels for every distinct value; its required threshold parameter is fixed to the least enumerated sum, so only the whole-support identity is used. The native exact mean and variance are reconciled independently from the tuple groups. No threshold selection, guess, actual probability or wagering.

## Output and replay

- lesson.json exact authored input bytes.
- worksheet.txt lists the invented piles and blank counting tasks.
- answer-key.txt lists each sum, count/fraction and all ordered label tuples plus exact mean and variance.
- report.json schema/title/credit/source SHA, pile order and counts, total tuple count, distribution with each integer sum, count, fraction and tuple witnesses, exact native aggregate check.
- manifest.json SHA256 of four payloads.

Build and verify share an 8 MiB packet bound, checked before opening any destination. Build requires fresh absent .zip, exits0 with SHA. Verify uses independently held exact original source and digest, recreates and compares each byte. Malformed input, oversized result, occupied output or changed/re-pinned packet exits2. No destination created on packet-size bound. Incomplete interrupted writes should be replaced by a fresh output path. Keep source and trusted digest together. Hash is not a signature. Outputs local and deterministic, no external or actual operations.

## Qualification and rights

    python -B -m unittest -v
    (cd upstream && python -B -m unittest -v)
    sha256sum -c SHA256SUMS
    python -OB package.py fresh.zip

Five integrated tests, including 162 independent signed/repeated-number pile examples using direct nested enumeration, actual CLI exact replay, altered/re-pinned packet rejection, output cap before write, optimized absent/directory/exact symlink/omitted main manifest refusal. Four unchanged original native tests include thirteen analytic binomial cases and 96 independent signed examples, 6,144 tuples. Complete exact original MassConvolution archive/source, original MIT and NOTICE retained. Same-runtime deterministic fixed inventory including original file pins. See PROVENANCE.md and LICENSE-SYNTHICSOFT-ATTRIBUTION.
