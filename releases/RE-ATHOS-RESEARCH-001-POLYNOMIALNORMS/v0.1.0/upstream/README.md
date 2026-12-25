# OrthogonalWitness v0.1.0

Build a monic orthogonal polynomial basis on any rational interval from degree zero through degree 12. The tool returns each polynomial's ascending rational coefficients and the integral of its square. These exact outputs are useful for checking symbolic calculations and numerical-analysis exercises.

Run `python3 -I -B orthogonalwitness.py EXAMPLE.json`. Supply two rational interval endpoints and max_degree. Invalid intervals or degree requests exit 2 without JSON. This implements a uniform integral, not a data regression or custom probability weighting.

[NIST DLMF §18.3](https://dlmf.nist.gov/18.3) supplies the orthogonality and normalization constants for Legendre polynomials, and [§18.5](https://dlmf.nist.gov/18.5) gives Rodrigues formulas. This tool instead orthogonalizes monomials using exact integral moments. The authored unit-interval quadratic is x²−x+1/6, with squared norm 1/180. An independent Rodrigues construction verifies every coefficient and norm across all 13 allowed degrees on [−1,1].

ATHOS public mathematical research, 2026-12-15 12:40:07 UTC. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
