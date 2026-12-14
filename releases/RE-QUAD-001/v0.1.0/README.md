# GaussRibbon v0.1.0

GaussRibbon lets numerical-methods students and reviewers see how the three-point Gauss–Legendre rule approximates a definite polynomial integral, and where the answer starts to diverge from the analytic result. It runs offline on Python's standard library and reports exact fractions for both results and their difference. Open source lets a class or reviewer reproduce the ledger from its inputs without a numerical black box.

```sh
python -B gaussribbon.py -1 1 0,0,0,0,0,0,1 --panels 2
python -B -m unittest discover -v
```

Enter coefficients from the constant term up, so the example integrates x⁶. Use decimal endpoints, degree at most 20, and up to 200 equal panels. For x⁶ over [-1,1], one panel gives 6/25 against 2/7 exactly; two panels reduce the absolute error from 8/175 to 1/1400. In each panel the symmetric nodes cancel odd moments and make the remaining moments rational, so no square-root rounding enters the reported result. This is a polynomial audit, not an arbitrary-function parser or a certified error estimate for nonpolynomial integrands.

Method reference: [NIST Digital Library of Mathematical Functions, §3.5(v), Gauss Quadrature](https://dlmf.nist.gov/3.5#v). Verification: 270 direct antiderivative controls for degrees zero through five, an analytic degree-six error case, and independently evaluated floating-point quadrature nodes on three partitions.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT license and attribution notice included.
