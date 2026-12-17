# UniformTailMixedSourceLoss v0.1.0

**Marking one missing measurement source does not make a second, unmarked wrong source harmless.** In the fixed four-source example, width 5/128 costs 5 when at most one source reports incorrect codes. If one source may also be missing and marked as such, reaching the same exact expected-excess width costs 11. Three sources cannot narrow the fully calibrated prior width 5/48 under both allowances, no matter how finely the readings are quantized. Four sources make strictly narrower width possible here; merely having four does not guarantee it for arbitrary probes.

## Model and reproduction

Known aligned coarse/fine floor grids and matched profile calibration from UniformTailQuantizedProbe. Sources partition the fixed reading slots. A marked missing source can remove its entire batch, and one other surviving source can change its readings to arbitrary integer codes. An estimator receives the common erasure identity, not the identity of the source that reports incorrectly. The budget pays declared positive costs for fine readings. The model uses synthetic source-level observation faults and does not describe a real sensor.

```sh
python -I -B drop_source_precision.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Let d count whole source vectors on which a candidate pair disagrees. The pair can produce a common observation with one marked erasure and one unmarked bad source per candidate law exactly when d ≤ 3. Necessity: a common erasure removes at most one disagreement, and the two candidates can explain at most two others as wrong. Sufficiency: erase one disputed group if needed and split at most two remaining mismatches between the candidates. With no marked erasure, the cutoff is d ≤ 2. A width supremum over exact affine quantizer cells follows from this compatibility test, with singleton boundary states included. It need not occur at a cell closure endpoint. A separate direct oracle enumerates the common erasure, each candidate's allowed wrong source, and the common bins forced by unchanged readings. It checks 48 full frontiers and 1,536 allocations. This is mixed marked/unmarked source loss, distinct from assigning source layouts under unmarked-only faults.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
