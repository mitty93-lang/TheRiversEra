# DecimalView Cards Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Purpose and intended users

An offline elementary mathematical worksheet for teachers explaining exact rational values versus rounded decimal strings. Learners compare two invented rational numbers at 2, 4 and 12 decimal places using nearest ties-to-even; calculate signed rounding difference exactly; distinguish equal original numbers, equal displayed numeric values and identical display strings. No real data, physical units, surveying, financial computation, optimization, hardware, network or actual records. Unlike ShareCards fraction normalization or GrayStep integer value remapping, this exercise never changes the original number, only its displayed decimal representation. Original FootTrace contributes only the exact pure twelve-place formatting helper; no actual surveying program/constants.

## Install and quickstart

Extract into writable local folder. Python 3.10+ standard library; Windows use py -3; no dependencies/accounts/network.

    python -B studio.py review examples/lesson.json
    python -B studio.py build examples/lesson.json lesson.zip
    python -B studio.py verify examples/lesson.json lesson.zip

Extract packet and open worksheet.txt separately for learners, answer-key.txt for teacher. Example 1/8=0.125 is exactly halfway at two places; retained digit2 even so 0.12. 27/200=0.135 rounds0.14 because digit3 is odd. 1/3 versus3333/10000 share displayed 0.3333 at four places but differ exactly. Negative tiny −1/200 rounds to literal -0.00 while exact zero displays0.00; displayed numeric values are equal, literal strings differ. A twelve-place tie is illustrated by 1/2000000000000 versus3/2000000000000. All are invented mathematical numbers.

## Authoring

UTF-8 JSON exact root title, cases. Title printable trimmed1–100. Cases1–32, unique card- followed by1–2 ASCII digits, exact fields id/first/second. A value is integer −20..20, or string signed integer or exact fraction with numerator ≤15 digits and denominator 1–15 digits positive/nonzero, absolute magnitude≤20. No floats, Boolean, expressions, physical units, actual records or unknown values. Strict JSON ≤16KB, duplicate/unknown fields malformed values held.

## Method and architecture

Authored exact fractions → source fragment pin → integer quotient/remainder at each display precision → nearest ties-to-even magnitude rounding → retain negative sign for a negative value rounded to zero → calculate exact signed difference display-number minus input-number → compare exact values and each display separately. For p decimal places, multiply absolute numerator by 10^p and divide by denominator. If twice remainder is larger than denominator round up; if equal, increase odd quotient only. Otherwise retain quotient. DecimalView independently verifies its 12-place string against original FootTrace's pure formatting function using explicit Decimal ROUND_HALF_EVEN in local context. The original Decimal str formatter may use exponential text at tiny magnitudes (e.g. 0E-12); this original spelling is retained separately, and comparison to the fixed twelve-place worksheet uses its exact fixed-point format. The report contains source literal, exact Fraction, displays, halfway flags, signed errors and equality flags. No guessing, measurement or optimization. Display length alone is not accuracy.

## CLI and packet

review SOURCE prints report JSON read-only; build SOURCE OUTPUT creates fresh exclusive local ZIP; verify SOURCE PACKET regenerates the full archive from independently trusted exact source and checks byte identity. Files source.json authored bytes, report.json all exact fractions and rounded display comparisons, worksheet.txt unanswered practice, answer-key.txt exact solution, manifest.json payload digests. Inert .txt/.json outputs; no automatic rendering, actual printing, network or external effects. No DB/service. Retain original source; copy to new source/output for revision. Exit0 success, exit2 malformed/nonregular input, occupied/missing destination or replay mismatch. Digests identify bytes not signer identity. Same runtime/compression library for byte-exact archive.

## Qualification and rights

    sha256sum -c SHA256SUMS
    python -OB -m unittest -v
    python -OB package.py fresh.zip

Actual CLI and 1,836 independent exact rational Decimal references, signed zero, ties both directions and multiple decimal places, invalid schema/Boolean and literal controls, rehashed packet and optimized directory/symlink/omission manifest guards. Original FootTrace v0.1.0 remains unchanged; only pure decimal formatter dedented with necessary standard-library imports, exact original MIT/NOTICE and canonical additional attribution license retained. No unrelated parent program or data. See PROVENANCE.md. Private candidate.
