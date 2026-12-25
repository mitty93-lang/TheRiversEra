# UnitLead Cards Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

Offline invented signed number strips for teaching why dividing by positive magnitude preserves all signs whereas dividing by a negative first card reverses nonzero signs. Compare two explicit first-card division conventions, not chained user-selected divisors or removing zeros. No polynomial or root calculations, applied normalization, actual records, optimization, hardware, models or network.

## Install and use
Extract locally, Python 3.10+ standard library only. No accounts or dependencies.

    python -B studio.py review examples/lesson.json
    python -B studio.py build examples/lesson.json lesson.zip
    python -B studio.py verify examples/lesson.json lesson.zip

Open worksheet.txt and answer-key.txt separately in a plain text editor after extracting generated packet. Teachers can manually print them; no printing happens automatically. Retain original source independently for exact replay; digest is integrity, not authentication.

## Author and method
Exact JSON title and cases: trimmed printable title 1–100 characters, 1–32 cases, each with id matching card-[0-9]{1,2} (unique, card-0 and card-00 are distinct valid IDs) and row of 1–6 exact JSON integers from -4 through 4, first card nonzero. Later zeros are kept. No boolean/float/extra or duplicate fields. Input 16,000 bytes max. Convert each card to exact Fraction; original native expression divides each by abs(first). Compare result with separate division by signed first, then multiply magnitude result by absolute first to restore. First number becomes -1 or 1 with magnitude division and +1 with signed division. Results are identical exactly when first is positive, since first nonzero. All zeros retain zero. The example [-2,1,0,-1] gives [-1,1/2,0,-1/2] by magnitude and [1,-1/2,0,1/2] by signed divisor. A leading zero is rejected rather than trimmed or replaced. JSON row is integers; absolute_divisor, signed_divisor and all values inside result and restored lists are reduced fraction strings, whole values integer strings; sign-preservation, two_rows_equal and leading_negative are JSON booleans.

## Workflow and troubleshooting
review SOURCE prints report only; build SOURCE OUTPUT creates fresh deterministic ZIP with source.json, report.json, worksheet.txt, answer-key.txt, manifest.json; verify SOURCE PACKET replays all exact bytes. Exit 0 success; exit 2 invalid input, altered packet, unavailable or occupied output. Choose fresh local filename, keep original independently. Literal text output no executable content or generated HTML.

## Qualification and rights

    sha256sum -c SHA256SUMS
    python -B -m unittest -v
    python -OB -m unittest -v
    python -OB package.py rebuilt.zip

16,806 invented signed rows independently verified by multiplying back each quotient and checking sign relation, plus native example, malformed, literal, occupied, rehashed altered packet and strict manifest omission/nonregular tests. Deterministic ZIP exact inventory normalized metadata; needs same compression library. Pure RootCensus arithmetic fragment only, original MIT/NOTICE and canonical attribution license included. See PROVENANCE.md. No external publication in candidate.
