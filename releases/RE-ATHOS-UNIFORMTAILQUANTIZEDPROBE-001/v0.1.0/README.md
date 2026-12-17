# UniformTailQuantizedProbe v0.1.0

**Changing the bin grid can halve the remaining ambiguity without increasing the number or resolution of readings.** On a controlled example with five cutoff frequencies rounded down to bins of width 1/12, one unknown wrong code leaves a worst-case expected-excess width of 5/48 on the zero-origin grid. Shifting the fixed common origin by 1/48, 1/24 or 1/16 cuts the width to 5/96. These are exact supremal widths over the declared mixture and candidate origins, not sample estimates.

## Model and reproduction

Draw from four unit uniforms on [0,1], [1,2], [2,3], [3,4], with weights `1/4 + x(1,-3,3,-1)/12` for `-1 ≤ x ≤ 1`. The perturbation preserves normalization, mean 2 and raw second moment 16/3, since its coefficients annihilate polynomials of degree ≤2 in the interval index. Each reading records `floor((P(Y>cutoff)-origin)/step)`. The target is E[(Y-target)+]. The worked target is 3/2. Use exact rational strings:

```sh
python -I -B quantized_probe.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

## Exact width

Both the tail probabilities and target excess are affine in the mixture coordinate. All preimages of bin boundaries, together with both endpoints, partition the line into open intervals and singleton points. The solver encodes each cell independently, including singleton ties; floor bins are left-closed and right-open. Two honest code vectors can produce a single common report with at most one arbitrary substitution per law precisely when their Hamming distance is at most two: each substitution changes at most one coordinate, and up to two disagreements can be split between the two laws. With zero substitutions, the vectors must agree. Within a compatible pair of cells, the affine objective difference has supremum given by the farther closure endpoints. Those endpoints may not themselves be compatible. The emitted limiting pair is not necessarily an attaining witness. The independent oracle instead chooses the common coordinates, enumerates their reported bins and solves direct affine inequalities.

## Scope

UniformTailProbeStability models regular additive error and affine drift over a larger two-dimensional calibration family. This release fixes a different declared one-dimensional family and assumes known quantization with no pre-quantization error or drift. Its numbers are not accuracy comparisons between those models. The design compares declared origins only; it does not optimize continuously over all origins. Arbitrary code substitution is a synthetic measurement fault, not a hardware claim. No real spacecraft or sensor data were acquired.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
