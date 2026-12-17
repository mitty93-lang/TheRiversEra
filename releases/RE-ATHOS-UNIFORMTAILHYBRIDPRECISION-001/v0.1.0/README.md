# UniformTailHybridPrecision v0.1.0

**Buying some precision up front and keeping one optional upgrade can beat both extremes.** Five source-tagged measurements have different upfront and late prices. Under one marked missing source and one unmarked wrong surviving source, the exact worst-case budget for expected-excess width 5/128 is 20 if everything is prepaid, 21 if all purchases wait, and 19 if both stages are allowed. The hybrid policy prepays slots 1 and 2 for 14; it adds slot 3 for 5 only if source 0, 1 or 2 is missing. Slots and source labels in the worked fixture use zero-based indexing.

The calibrated four-component uniform mixture, fixed aligned floor bins, candidate laws along a known one-dimensional mixture segment, and hard worst-case width follow the preceding work. The candidate laws themselves form a continuum; their affine quantizer cells are finite. Early purchases are nonrefundable; late upgrades can use the observed missing-source label, but no reading values and no unmarked-error identity. Positive declared early and late prices are not required to have one common discount direction. A plan must guarantee the threshold under every declared absence, including no absence.

```sh
python -I -B hybrid_precision.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

## Exact argument

Condition on the shared marked erasure. Outside it any compatible pair of honest readings can differ in at most two whole source vectors: each law may explain one such vector as incorrect. With nested bins the exact pair-separation information is computed by affine quantizer cells, including singleton boundary states. For an early mask, choose the cheapest allowed late subset in each branch that brings its width to the target; that branch can consider only surviving, not-yet-purchased slots. The hard total is the early price plus the maximum of those branch minima. Enumerating all early masks gives the exact threshold cost, with explicit infeasibility for unattainable thresholds. A separate direct common-bin oracle checks feasible terminal survivor sets and 120 exact target comparisons over 12 matched geometry/price menus. Numbers are synthetic charges, not real sensor costs or hardware qualification.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
