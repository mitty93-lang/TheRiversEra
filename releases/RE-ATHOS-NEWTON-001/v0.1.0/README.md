# NewtonWitness v0.1.0

Recover an exact interpolation polynomial for rational samples. Read the fitted value at each query and see what the remaining samples would predict if any one point were withheld. This is useful for checking mathematical tables, lab exercises and exact numerical benchmarks.

    python -I -B newtonwitness.py EXAMPLE.json

Use Python 3.10+ without dependencies. JSON takes 2–32 distinct [x,y] samples and 1–64 query coordinates, supplied as integer values or strings such as "1/2". Output lists the Newton coefficients in input order, exact rational predictions, explicit query relation to the sample range, and leave-one-out rows. An out-of-range result is marked as a polynomial extrapolation, not a validated prediction. Duplicate coordinates, including equivalent fractions, return exit 2 with no report. No statistical prediction or robustness assessment is implied.

[NIST DLMF §3.3](https://dlmf.nist.gov/3.3) defines Newton divided differences and Lagrange interpolation. If the degree of the full interpolant is at most n−1 and its highest-order Newton coefficient is a, subtracting the reduced interpolant for sample i leaves a times the product of (x−xⱼ) over all other nodes. Testing independently rebuilds the reduced fit using the explicit Lagrange basis.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
