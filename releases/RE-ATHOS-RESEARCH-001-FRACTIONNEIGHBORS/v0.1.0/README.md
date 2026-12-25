# ATHOS FractionNeighbors Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. The Rivers Era abstract fraction arithmetic education.

## Purpose

Create separate printable lesson and answer-key files showing which reduced fractions appear when increasing the allowed denominator by one. The original FareyWitness counts fractions in a specified interval. FractionNeighbors instead compares two consecutive complete bounded classroom number lines, presents every earlier neighboring pair, calculates its mediant and shows exactly whether the mediant is introduced at the next order. This is elementary fraction ordering and arithmetic only.

## Run

Extract to a writable directory. Python 3.10+ standard library; no network, accounts or other packages.

    python -B fractionneighbors.py build EXAMPLE.json lesson.zip
    python -B fractionneighbors.py verify EXAMPLE.json lesson.zip 7f957ed0d8ad4b6adfdd4beb980eb7cb67aab197b252ee70f9806c744e5846c6

For different lessons use the digest printed by build. Extract worksheet.txt separately for the exercise and answer-key.txt for checking. The example increases order 2 to 3, 3 to 4 and 4 to 5. Order 2 sequence is 0,1/2,1; order 3 adds 1/3 and 2/3. Between 1/3 and 1/2 the mediant is 2/5, so it does not enter order 4 but enters order 5. The three transitions introduce 2, 2 and 4 fractions.

## Author a lesson

    {"schema":"athos.fractionneighbors.lesson.v1","title":"Fraction practice","orders":[1,2,5]}

Save as practice.json; build practice.json practice.zip. Root exactly schema/title/orders, strict UTF-8 JSON up to 64 KiB with unique keys. Title trimmed printable 1–120 characters. Orders a list of 1–16 distinct whole integers 1–40, no booleans or floats. Each order n is compared to n+1, requested order retained. The range purposely covers ordinary classroom denominators only.

## Method

Original native FareyWitness supplies the ascending reduced-fraction sequences from 0 to 1. The mediant of fractions a/b and c/d is (a+c)/(b+d), with numerator and denominator added separately. It is not usually their ordinary arithmetic mean. For neighboring fractions at order n, the denominator sum exceeds n. If the sum equals n+1, exactly that mediant enters the next sequence; otherwise this gap remains unchanged. The new worksheet independently assembles the expected order n+1 sequence from those gap insertions and requires exact equality with the original native sequence. Integers 0 and 1 use denominator1; fractions printed in reduced form. This product provides no applied or operational use.

## Packet and integrity

- lesson.json exact authored source bytes.
- worksheet.txt separate printable prompts with blank answer fields.
- answer-key.txt precise candidate mediants and insertion outcomes.
- report.json schema, title, credit, source SHA, transitions with old/new order/count/sequences, inserted count, per-gap left/right fractions, denominator sum, candidate mediant and actual inserted fraction or null.
- manifest.json SHA256 values for the four payloads.

Build and verify share an 8 MiB packet cap. Build validates packet size in memory before opening the destination. Build requires a fresh absent .zip and prints digest, exit0. Verify requires exact original source and independently saved digest, compares every byte of reconstructed packet, rejects changed or repinned output. Bad source/occupied file/too large output/replay mismatch exit2; a size rejection creates no destination. If interrupted write leaves incomplete file, choose a new absent filename. Keep source and packet together. SHA identifies bytes, not a signature.

## Tests and rights

    python -B -m unittest -v
    (cd upstream && python -B -m unittest -v)
    sha256sum -c SHA256SUMS
    python -OB package.py fresh.zip

Four integrated tests, including independent literal reduced-fraction sets for all 40 consecutive-order transitions, all gap comparisons, malformed choices, real CLI replay, altered/pinned packet rejection and output-bound hold. Three unchanged native tests include independent 52 complete sequences and 840 interval queries. Complete original archive/source, MIT and notice preserved. Fixed exact manifest and original pins, same-runtime deterministic archive. See PROVENANCE.md, LICENSE, NOTICE and canonical LICENSE-SYNTHICSOFT-ATTRIBUTION.
