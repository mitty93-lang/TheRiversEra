# RootCensus v0.1.0

Count distinct real polynomial roots inside an open interval without finding approximate roots. RootCensus reports the exact signs in a Sturm chain at each endpoint so readers can check the result. Repeated roots count once. Endpoints cannot themselves be roots.

    python rootcensus.py -2 2 1 0 -2
    python -m unittest -v

This example counts two roots of x²−2. Supply coefficients from highest degree to constant term, with at most 25 values. Python 3.10+, no dependencies. This is an offline algebra worksheet, not a general equation parser.

[Sturm’s original memoir](https://pnp.mathematik.uni-stuttgart.de/igt/eiserm/enseignement/Sturm-memoire-transcrit.pdf) describes the difference in sign variations. Tests independently construct polynomials from known factors and count the roots of 750 interval cases directly from those factors.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
