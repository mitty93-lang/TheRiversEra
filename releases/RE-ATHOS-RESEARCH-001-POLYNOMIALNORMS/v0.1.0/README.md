# ATHOS PolynomialNorms Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. The Rivers Era abstract polynomial arithmetic education.

## Purpose

A classroom worksheet showing how a declared rational polynomial can be expanded exactly in an orthogonal monic polynomial basis and how its squared integral equals the sum of the squared basis contributions. The original OrthogonalWitness constructs the basis and norms. PolynomialNorms extends that result to exact coefficient expansion, reconstructed monomial coefficients, complete Gram-matrix witnesses and individual norm contributions. Unlike polynomial identity, interpolation or degree-elevation exercises, the lesson focuses on a fixed uniform integral inner product and exact expansion identity. No fitting, projection of measured data, truncation, optimization, physical interpretation or actual records.

## Run

Extract to a writable local folder. Python 3.10+ standard library, no account or network.

    python -B polynomialnorms.py build EXAMPLE.json lesson.zip
    python -B polynomialnorms.py verify EXAMPLE.json lesson.zip fac2dc058a9a02c5f607211984640a13e3a8fea88aa9d39427ab5b3667e175fc

For a new lesson retain the digest printed by build. Extract worksheet.txt separately and check answers in answer-key.txt. Example interval [0,1] has basis 1, x−1/2, x²−x+1/6. The invented polynomial x² expands with basis coefficients [1/3,1,1]; squared integral 1/5. The polynomial 1+2x has squared integral 13/3. Zero polynomial has zero contributions. The report shows all exact rational numbers.

## Author a lesson

    {"schema":"athos.polynomialnorms.lesson.v1","title":"Invented polynomial","interval":[0,1],"polynomials":[{"id":"sample","coefficients":[1,"1/2",2]}]}

Save as practice.json; build practice.json practice.zip. Root exactly schema/title/interval/polynomials. Strict UTF-8 JSON ≤64 KiB with unique keys. Title trimmed printable1–120 characters. Interval exactly two bounded integer or quoted rational/decimal endpoints with left < right. Exact number format from native OrthogonalWitness, integer magnitude <10^12 or quoted string ≤24 chars. 1–16 polynomials, each exact id/coefficients, unique lowercase letter-leading ID max40 with letters/digits/hyphens. Ascending monomial coefficients 1–7 entries (degree0–6) using same bounded rational format. Remove trailing zero coefficients; zero polynomial is represented as [0]. Booleans, floats, nonfinite, repeated IDs and invalid ranges reject.

## Method

For polynomials p,q the classroom inner product is the uniform exact integral of p(x)q(x) on the declared interval. Original OrthogonalWitness gives the monic orthogonal basis from degree0 to the highest supplied degree and squared integral of each basis polynomial. This app checks the complete Gram matrix (off-diagonal zero, diagonal native squared integrals), eliminates highest monomial coefficient first using the monic basis, reconstructs all original coefficients and computes each contribution as squared expansion coefficient times native squared norm. It independently checks equality against the direct integral of the square of the original polynomial. All expansion coefficients are retained; no approximate fitting or optimization. The report includes zero weights for smaller degree polynomials in the same declared basis.

## Output, integrity and recovery

- lesson.json exact authored source bytes.
- worksheet.txt printable basis and blank answer fields.
- answer-key.txt exact expansion coefficients, squared integral and contribution breakdown.
- report.json schema, credit, source SHA, interval, native basis/coefficients/norms, full Gram matrix, original monomial coefficients, expansion weights, reconstructed coefficients, norm contributions and direct/basis squared-integral result.
- manifest.json SHA256 values of four payloads.

Build and verify share an 8 MiB packet cap checked before destination creation. Fresh absent .zip required; build prints digest and exits0. Verify uses independently retained digest and original source, replays and compares every byte. Repinned altered output, wrong source, malformed numbers, bounds or occupied destination exits2. Bound rejection creates no destination. Use another absent path after interrupted writing. Keep original lesson and trusted digest together. SHA is not a signature. No real data, physical or external operation.

## Qualification and rights

    python -B -m unittest -v
    (cd upstream && python -B -m unittest -v)
    sha256sum -c SHA256SUMS
    python -OB package.py fresh.zip

Five integrated tests, including 108 independent rational polynomial/interval reference cases with separate coefficient product and antiderivative calculation; actual CLI replay, altered/repinned packet, output-bound hold, optimized absent/directory/exact-byte symlink/omitted manifest guards. Three unchanged original tests include independent Rodrigues coefficient/norm identities through degree12. Complete original ZIP/source, MIT and notice preserved. Strict fixed distribution membership, original pins and same-runtime exact deterministic build. See PROVENANCE.md and canonical LICENSE-SYNTHICSOFT-ATTRIBUTION.
