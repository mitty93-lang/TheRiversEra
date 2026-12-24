# SeasonPattern Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. The Rivers Era, historical climate data education programme.

An offline fictional classroom lesson comparing seasonal sequence classification rules. Begin with a short invented decimal sequence; inspect a fixed reference rule, then vary magnitude threshold and required consecutive length. The complete report displays qualifying maximal runs, membership at every position, the exact change from the reference, newly included and removed positions, and whether a run touches either available data boundary. It is an exercise in the sensitivity of declared mathematical labels to a rule, not a forecast, scientific climate finding, official classification, physical-system model or operational recommendation. Only invented input values are intended.

The original SeasonWeave reads a historical NOAA source table using a fixed legacy threshold and minimum run length. SeasonPattern adds a distinct classroom rule-comparison workflow, using the original exact run engine only as a cross-check on synthetic reference fixtures. RainMonth and ModelCalendarAudit are separate archive completeness and calendar tools. No new historical source is fetched and no NOAA classification is issued.

## Start

Extract the ZIP to a writable local folder. Python 3.10+ standard library. No internet, service or accounts.

    python -B seasonpattern.py study EXAMPLE.json report.json
    python -B seasonpattern.py verify report.json ACTUAL_SHA256

Use the digest printed by study for ACTUAL_SHA256. Open the report as JSON. Included expected EXAMPLE-REPORT.json SHA-256 05fe925d7e7a97077c4dcf0571a7682379484a1b6eb51e993198c39afdd893b2. Use fresh filenames.

The example has a five-position positive group, a neutral position, a five-position negative group, and a final negative value of insufficient magnitude under the reference rule. Changing threshold from 0.5 to 0.4 (minimum length remains five) includes one additional negative position. Increasing minimum length to six at threshold 0.5 removes all ten reference qualifying positions. A second sequence has only four exactly qualifying consecutive positive values; the reference excludes that run, but an alternative minimum length four includes those four positions. Varying a rule changes labels on identical input, not the input itself.

## Author a worksheet

    {"schema":"rivers.seasonpattern.lesson.v1","cases":[{"id":"case-example","values":[0,"0.5","0.5","0.5","0.5",0],"rules":[{"threshold":"0.5","minimum_length":4}]}]}

Save as toy.json and run study toy.json toy-report.json. Root has schema,cases only; 1–6 case objects with exactly id,values,rules. Unique id case- plus a lowercase letter and up to 29 lowercase letters/digits/hyphens. Values list 6–48 consecutive abstract seasonal positions, integers or quoted decimal strings with at most two whole/two fractional digits and magnitude <=5, no floats, booleans, exponent notation, missing values, or nonfinite values. Rules list 1–8 distinct threshold/minimum_length pairs, exact threshold 0.1–2, integer minimum length 1–12. Strict UTF-8 source <=32 KiB, malformed or duplicate JSON fields reject. No real climate measurements, coordinates, dates, identities, or personal information in user lessons.

## Rule and interpretation

The fixed classroom reference is magnitude at least 0.5 and five or more consecutive positions. For any declared threshold t, a position is positive when value>=t, negative when value<=-t, neutral otherwise. Adjacent positions of the same sign form maximal runs. Only nonneutral runs meeting minimum length are included. Equal-to-threshold values count. Neutral positions or sign changes break runs. Membership uses +1, -1, or 0 for included positive, included negative or excluded positions. A boundary flag means only the observed fictional sequence begins or ends at the run, not that a real episode began or ended there.

Every input remains exact Decimal; no rounding. Each alternative has its own qualifying runs and membership, changes list of positions differing from reference, count of newly included positions and count of removed positions. Changing rule definitions does not estimate a probability or predict the next position. The baseline is independently compared to the preserved SeasonWeave routine by constructing a temporary in-memory format-compatible synthetic fixture with invented sequential calendar labels solely for parser comparison, then mapping labels back to one-based positions. These labels are not dates of actual observations. The historical NOAA file retained inside the exact original release is not used by the new worksheet.

## Report, replay, and privacy

Canonical JSON includes exact source bytes in base64, their SHA-256, engine and original native engine digests, case values, rule parameters and all results. The baseline fixture digest identifies the exact synthetic input used in the independent native comparison. A study writes a fresh report exclusively after complete validation. Verify checks a separately retained trusted report digest, reads a regular local file <=1 MiB, recovers exact original input and replays every result byte. Repinned altered output fails the replay. A digest is an integrity reference rather than an identity signature. Keep lesson and report local. Exit 0 success, exit 2 validation, file or replay error.

## Qualification and source rights

    python -B -m unittest -v
    (cd upstream && python -B -m unittest -v)
    sha256sum -c SHA256SUMS
    python -OB package.py NEW.zip

Five integrated and six unchanged original native tests. Independent literal qualifying-window oracle exhaustively checks 729 six-position sequences with nine rules each (6,561 memberships, 39,366 cell comparisons), validates every reported maximal run and boundary, and compares every reference-rule result against the unchanged original engine. Exact examples, malformed input, native CLI replay, repinned altered report rejection, no overwrite and optimized mandatory-entry omission protection. Original SeasonWeave complete source and exact rebuilt canonical archive retained, including original NOAA historical source credit. No physical, official or predictive climate qualification.

See PROVENANCE.md, NOTICE, MIT LICENSE and canonical LICENSE-SYNTHICSOFT-ATTRIBUTION.
