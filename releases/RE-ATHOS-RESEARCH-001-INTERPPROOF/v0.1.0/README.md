# ATHOS InterpProof Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. The Rivers Era, abstract classroom mathematics research.

InterpProof is an exact local worksheet for constructing a polynomial from declared rational coordinate/value pairs, checking its identity against an independently computed matrix result, and exploring the difference between fitting every supplied node and matching further declared values. It provides a complete lesson: exact Newton divided-difference table, power coefficients, node identity, matrix certificate, individual extra comparisons, and a leave-one-out teaching exercise. This is dimensionless abstract mathematics, not measurement calibration, physical engineering, prediction, optimization, control, or cryptanalysis.

## Start

Extract into a writable local folder. Python 3.10+ standard library only. No accounts or network. Use py -3 on Windows if needed.

    python -B interpproof.py study EXAMPLE.json report.json
    python -B interpproof.py verify report.json ACTUAL_SHA256

Replace ACTUAL_SHA256 with the digest printed by study. The included expected EXAMPLE-REPORT.json is a complete canonical report; its SHA-256 is f6a3c0b4e792627010586a462dceb689bbb71ccb01d4e3f1ed93a6f0fd5df7ff. Inspect it directly in a text editor or JSON reader. New report filenames must be fresh.

The example has three cases. case-quadratic uses (-1,1), (0,0), (2,4), giving x squared, with exact coefficients [0,0,1]. The extra coordinate 1 has expected value 1 and agrees; the extra coordinate 3 declares 8 but the polynomial gives 9, a difference of 1. Both are retained. case-line uses deliberately unsorted nodes and produces [1,2,0], so the true degree is 1 although three nodes permit degree <=2. Its two additional checks agree. case-zero produces the identically zero polynomial; degree is null because a zero polynomial's degree is undefined.

## Write your own worksheet

    {"schema":"athos.interpproof.lesson.v1","cases":[{"id":"case-toy","nodes":[[0,1],[2,5]],"checks":[[1,3],[3,7]]}]}

Save as toy.json and run study toy.json toy-report.json. The interpolation is 1+2x, both extra values match, and each leave-one-out fit is constant through the remaining node. The worksheet reports these exact differences without claiming a general empirical prediction.

Root fields schema,cases only. Schema exactly athos.interpproof.lesson.v1, 1–12 cases. Each case has id,nodes,checks only. Unique id case- followed by a lowercase letter and at most 29 lowercase letters/digits/hyphens. Nodes list 2–6 distinct coordinates, checks list 1–8 distinct coordinates disjoint from nodes. Each is a two-element array [coordinate,value]. Integer and quoted rational forms (e.g. -2 or "3/4") supported; magnitude <=12, reduced denominator <=10, at most 3 numerator digits and 2 denominator digits. No floats, booleans, decimal strings or zero denominators. Strict UTF-8 input <=32 KiB, duplicate JSON fields and malformed numbers rejected. Node order matters for the displayed divided-difference table but not the final polynomial identity.

## Mathematical workflow

For n distinct coordinates there is exactly one polynomial of degree at most n-1 interpolating their n declared values. The Newton divided-difference column begins with given values. Each subsequent column subtracts neighboring prior entries and divides by the matching coordinate difference. The first value in each column gives the coefficient of a Newton basis product. The implementation converts to ascending ordinary power coefficients using exact Fraction arithmetic.

A separate retained native MatrixRelations matrix reduction solves the augmented Vandermonde equations using exact rational row operations. Its pivot columns must be all n coefficient columns and its last column must agree exactly with the Newton power coefficients. This is an independent algorithmic identity, not a statistical fit. Node identities and further declared checks are evaluated in the ordinary power basis. Every input check retains given, computed, equality and signed computed-minus-given difference. Leave-one-out removes each original node, interpolates the remaining nodes, and evaluates at the omitted coordinate; the reported difference illustrates how a smaller declared node set can change the polynomial. The separate test oracle uses direct Lagrange products at independent rational coordinates, not the Newton recurrence or native matrix solve.

## Output and replay

Canonical report includes exact source bytes in base64, SHA-256 of source, engine and native matrix code, credit and ordered cases. Power coefficients are ascending rational strings including trailing zero entries; degree is highest nonzero coefficient index or null for the zero polynomial. Divided-difference columns retain exact order; matrix certificate includes rank, pivots, free columns/nullity, nullspace basis and referenced reduced-row echelon matrix. The matrix certificate concerns the supplied augmented matrix; the unique polynomial follows from all coefficient columns pivoting. All values are exact. A mismatched extra declared value is a valid lesson outcome, not a command failure.

study creates a report exclusively at a fresh path after all validation. verify reads a regular local report <=1 MiB, checks the separately retained digest, reconstructs exact input bytes and repeats the calculation. It compares full canonical report bytes, so even a changed result with a newly computed transport digest rejects. A digest is an integrity reference, not a signature or proof of authorship. Exit 0 on completion, exit 2 for malformed input, file errors or replay mismatch. No external transfer, no sensitive inputs.

## Qualification

    python -B -m unittest -v
    sha256sum -c SHA256SUMS
    python -OB package.py NEW.zip

Five integrated tests: 150 independent rational lesson cases, 900 direct Lagrange evaluation comparisons and 600 leave-one-out comparisons, exact examples and invalid input, actual CLI/replay/tampering and exclusive output, and optimized packaging omission rejection. Prior MatrixRelations workbook concerns rank/dependencies and solving linear equations; Numerical Methods concerns sampled quadrature and convergence, PolyAlgebra concerns Bernstein representations and exact integral identities. InterpProof adds the explicit interpolation–identity–comparison–leave-one-out teaching workflow and retains original matrix code. No claim of physical or external validation.

See PROVENANCE.md, NOTICE, MIT LICENSE and the canonical LICENSE-SYNTHICSOFT-ATTRIBUTION.
