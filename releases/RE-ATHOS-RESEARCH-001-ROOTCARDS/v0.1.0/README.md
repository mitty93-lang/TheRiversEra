# ATHOS RootCards Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. The Rivers Era abstract rational algebra education.

## Purpose

A classroom worksheet for an explicitly factored monic polynomial: expand the invented factors, compare distinct roots with their multiplicities, and sort the declared roots into open interval interiors, endpoints and outside groups. Original RootWitness counts distinct polynomial roots using exact signs. RootCards adds the explicitly provided factor list, multiplicity grouping, endpoint distinction and separate learner worksheet/answer key. It never searches for, estimates, locates or optimizes unspecified roots. No applied physical model, engineering calculation, real data or actual operational application.

## Run

Extract into writable local directory. Python 3.10+ standard library, no account, network or dependency.

    python -B rootcards.py build EXAMPLE.json lesson.zip
    python -B rootcards.py verify EXAMPLE.json lesson.zip f6e96fff5b4aea398e0840644bb876a4637576660616109088917f6b070360f5

Use the build digest for different lessons. Extract worksheet.txt for learner and answer-key.txt for checking. Example polynomial (x+1)^2 x (x−3/2)^3 has degree6. Wide interval (-2,2) contains three distinct roots and total multiplicity6. Interval (-1,1) has one interior root and a left endpoint root of multiplicity2. Interval (0,3/2) has no interior roots and both endpoint roots. Interval (2,3) has zero. Native comparison is available for intervals whose endpoints are not roots, and explicitly held (not called) when an endpoint is a declared root; the classroom factor tally still gives exact interior and endpoint groups.

## Author a lesson

    {"schema":"athos.rootcards.lesson.v1","title":"Invented factors","factors":[{"root":-1,"multiplicity":2},{"root":"1/2","multiplicity":1}],"intervals":[{"id":"wide","bounds":[-2,2]},{"id":"edge","bounds":[-1,1]}]}

Save as practice.json; build practice.json practice.zip. Root exactly schema/title/factors/intervals. Strict UTF-8 JSON ≤64 KiB, unique fields. Title trimmed printable1–120 chars. 1–6 distinct rational roots with exact root/multiplicity fields, multiplicity integer1–6 and total degree≤6. Roots and endpoints use bounded integer or quoted rational/decimal (native exact format), reduced absolute numerator≤32 and denominator≤8. 1–16 intervals, each exactly id/bounds, unique lowercase letter-leading ID max32, bounds an ordered pair a<b. Booleans, float values, invalid rational terms, duplicate-equivalent roots, oversized degree or unordered bounds reject. Leading coefficient fixed to one. All inputs invented abstract factors, never unknown coefficients/real observations.

## Method

Multiply each monic factor (x−r) exactly as many times as its authored multiplicity to get ascending coefficients. Each declared rational root belongs to exactly one group per interval: left endpoint, strictly interior, right endpoint or outside. Count distinct interior factors and sum their multiplicities separately. For intervals without a root at either endpoint, native RootWitness is called on the exact expanded polynomial and must agree with the distinct interior factor count. It gives endpoint Sturm sign sequences and degree witnesses. The original native rejects root endpoints; the worksheet records endpoint-held with native=null rather than bypassing that contract. No extrapolation, numerical approximation or search.

## Output, integrity and recovery

- lesson.json exact authored source bytes.
- worksheet.txt explicit factors and each interval's blank answer fields.
- answer-key.txt exact ascending coefficients, group membership, interior distinct/multiplicity and native status.
- report.json schema/title/credit/source SHA, degree, expanded coefficients, per-interval bounds, grouped roots/multiplicities, interior counts, native status and report or null.
- manifest.json SHA256 of four payloads.

Build and verify share 8 MiB cap checked before opening destination. Fresh absent .zip required; build prints SHA and exits0. Verify uses independently retained original bytes and digest, recreates and compares each byte; changed or repinned archive rejects. Invalid input/oversized output/occupied file/replay mismatch exits2. Overbound leaves no output. Use another absent filename after interrupted write. Keep original source and digest together; digest is not a signature.

## Qualification and rights

    python -B -m unittest -v
    (cd upstream && python -B -m unittest -v)
    sha256sum -c SHA256SUMS
    python -OB package.py fresh.zip

Five integrated tests, including 630 independent exact factor/interval counts and 1,890 literal polynomial evaluation comparisons, actual CLI replay and altered/repinned output rejection, bound before write, optimized root manifest absent/directory/exact symlink/omission refusal. Three unchanged original tests include 200 independently generated factorizations. Complete exact original archive/source retained, original MIT and notice; canonical attribution exact. Fixed inventory and original pins, same-runtime deterministic ZIP. See PROVENANCE.md, LICENSE, NOTICE and LICENSE-SYNTHICSOFT-ATTRIBUTION.
