# ATHOS PolyAlgebra Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

An exact, offline classroom polynomial-algebra worksheet derived from the established CurveSplit educational mathematics lineage. Compare two abstract scalar Bernstein polynomials, even if written in different degrees; form their sum, difference and product; calculate exact integrals over the unit interval and every declared partition; and preserve a reproducible report. It teaches polynomial identities rather than physical curves, engineering bounds, optimization, targeting or control.

## Quickstart

Extract this ZIP to a writable local folder. Python 3.10+ standard library only. No accounts, internet or dependencies. Use `py -3` on Windows if needed.

    python -B polyalgebra.py study EXAMPLE.json lesson.json
    python -B polyalgebra.py show lesson.json PIN
    python -B polyalgebra.py verify lesson.json PIN

Replace PIN with the SHA-256 printed by study. The supplied example report is also included; its exact SHA-256 is 6f16cf0e5e6a44066cd087b6f162d0bd0c5adbc1e574cab1c83cc45becd36291. A report is readable JSON; show prints it after full deterministic replay. Verify confirms the precise original report bytes. Use a new destination name for each study.

The three example cases teach different identities:

* case-elevation: [0,1] and [0,1/2,1] both represent t. Their elevated coefficients are identical, difference is zero and product integral is 1/3. The partition at 1/3 and 2/3 gives three exact additive integral pieces.
* case-difference: t and 1-t are unequal, but their signed difference integrates to zero. Equal integrals do not establish equal polynomials.
* case-constant: a constant -2 times [1,2,3] integrates to -4. A constant is represented by one coefficient and an empty cut list gives a single whole-interval piece.

## Create your own worksheet

Save this UTF-8 JSON as toy.json:

    {"schema":"athos.polyalgebra.classroom.v1","cases":[{"id":"case-example","left":[1,2],"right":[0,1],"cuts":["1/2"]}]}

Run study toy.json toy-report.json. The sum coefficients are [1,3], difference coefficients [1,1] and product coefficients [0,1/2,2]. The corresponding integrals are 2, 1 and 5/6. In the result the exact coefficients and values are strings to prevent decimal rounding.

Root fields are exactly schema and cases; 1–12 case objects, exact fields id,left,right,cuts. IDs are unique, case- followed by a lowercase letter and at most 29 lowercase letters/digits/hyphens. Each polynomial has 1–5 rational coefficients; input values are signed integers or rational strings with up to three numerator and denominator digits, reduced magnitude <=20 and denominator <=100. No floats, booleans or zero denominator. Each cuts list has 0–5 unique strictly increasing interior rationals. All values are dimensionless. UTF-8 source <=32 KiB. Duplicate JSON keys, nonfinite constants, invalid fields and malformed data reject.

## What the worksheet proves

For degree n, coefficients a[i] give the sum of a[i] times the Bernstein basis B(i,n) = choose(n,i)t^i(1-t)^(n-i). Degree elevation rewrites the same polynomial without changing it. Two polynomials written at the same degree are identical exactly when every coefficient agrees, since the Bernstein basis is linearly independent. A zero integrated difference alone does not imply equality.

Sum and difference use coefficients at the common elevated degree. Product uses the identity B(i,n) B(j,m) = choose(n,i)choose(m,j)/choose(n+m,i+j) times B(i+j,n+m). Every coefficient is computed using Fraction. The integral of each basis function over [0,1] is 1/(n+1), giving the arithmetic mean of coefficients. Each declared partition uses the preserved original de Casteljau splitting recurrence in upstream/curve.py, with singleton coordinate tuples so it works on scalar coefficients. The segment's integral is its width times the mean of its local coefficients. The sum of segment integrals is checked exactly against the whole interval. Each segment midpoint is also evaluated, with a separate independent power-basis oracle used during qualification. The sum/product/difference relationships are identities, not empirical fits.

## Report and replay

Each case includes elevated left/right coefficients, exact polynomial equality, and sum/difference/product records: coefficients, whole integral, and ordered pieces with endpoints, local coefficients, integral and midpoint. The report embeds exact original input bytes in base64, source and engine SHA-256, original native curve code SHA-256 and author credit. The pin should be saved separately with trusted source artifacts. A pin is integrity evidence, not a signature; replay confirms consistency, not authorship. Keep source and report local; no external transmission. An edited source or engine creates a different report. A re-signed altered result fails full replay.

study exclusively creates a new report. show and verify read a regular local report up to 1 MiB, reject symlink files, and verify the supplied digest plus exact deterministic recreation. All argument, validation, file and replay failures return exit 2. Never use sensitive input. This standalone worksheet does not evaluate physical systems.

## Qualification and source lineage

    python -B -m unittest -v
    python -B package.py new-package.zip
    sha256sum -c SHA256SUMS

Four integrated tests cover examples, invalid data, native CLI report/replay/tamper/no-overwrite, 120 independent exact power-basis cases and 4,200 partition sample comparisons. The existing CurveSplit, SpanProof and BoundCheck archives are included unchanged for historical study, not executed by this worksheet. Only the preserved CurveSplit split recurrence is used. These three products already cover subdivision identities, interval-set depth and conservative interval expression enclosures respectively. PolyAlgebra adds a distinct end-to-end algebraic identity, degree-elevation, multiplication and exact additive-integral worksheet, not another calculator for those existing operations. BernsteinBounds concerns extrema enclosures, not this identity workflow.

MIT license and canonical Synthicsoft attribution grant included. See PROVENANCE.md for pinned source and previous artifacts.
