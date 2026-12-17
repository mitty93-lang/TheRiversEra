# UniformTailProtectedStatusPrecision v0.1.0

**Protecting two particular positions saves one bit; protecting three lets a three-bit code suffice.** In the fixed calibrated synthetic measurement problem, precision budget 9 achieves expected-excess width 5/128 with the following nondominated status compositions (protected, ordinary): (0,6), (2,3), and (3,0). One protected position still needs five ordinary bits, so it does not shorten a six-bit message. Budget 11 still needs no status. These are exact count tradeoffs under declared protection, not a claim about equipment that provides it.

A status word precedes precision purchase. Any one position, protected or ordinary, may be visibly erased. At most one surviving **ordinary** position may be wrong; a surviving protected bit cannot flip under the model. The estimator later learns the actual measurement-source erasure, and at most one other source of measurement values may be wrong independently. There are no measured rates or physical communication assurances.

```sh
python -I -B protected_status_precision.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

For incompatible status pairs, let dp and do count disagreement on protected and ordinary coordinates. Their possible receipts are disjoint exactly when dp ≥ 2, or dp = 1 with do ≥ 3, or dp = 0 with do ≥ 4. The receiver compatibility check still handles arbitrary higher-order purchase compatibility: pairwise separation alone is not assumed sufficient. The finite search enumerates column multisets independently within the two protection classes. A direct exact oracle derives 160 mask/status widths independently of the production cells and verifies explicit sufficient code constructions and the reported witnesses. With one protected bit erased, four missing sources need a length-five ordinary code. At two protected bits and only two ordinary bits, every protected pair would need distance at least two, impossible for four messages. The remaining bounds use ordinary puncturing or a zero lower bound. This is a distinct resource-class comparison, not merely increasing the original homogeneous length.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
