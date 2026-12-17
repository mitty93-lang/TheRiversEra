# UniformTailAdaptiveSourcePrecision v0.1.0

**Knowing which source is absent before buying fine readings reduces the exact precision budget.** In a synthetic four-source example, reaching expected-excess ambiguity width 5/128 needs a prepaid budget of 11. If the marked absence is already known when the precision decisions are made, the same worst-case guarantee needs 9. At budget 9 the best fixed prepaid plan leaves width 1/16. The contents and identity of a possible wrong surviving report are never known before precision selection.

## Model and reproduction

The four calibrated unit-uniform supports, same nested fixed-origin floor grid and positive declared prices come from the existing measurement studies. Each source holds a disjoint group of reading slots. No source or one source is visibly missing; additionally one surviving source may report arbitrary codes. Prepaid precision is charged for all chosen slots, even if a source later cannot send its batch. An adaptive plan chooses after seeing just the missing-source label or its absence and before any reported values. It pays only for selected surviving slots. The budget is a deterministic maximum per branch, not a mean; all branch outcomes must meet the guarantee.

```sh
python -I -B adaptive_source_precision.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

For each possible shared erasure and fine-slot set, the exact width is the largest target difference between two laws that can share a report. Outside the known erasure, at most two source disagreements can be explained by independently choosing each law's one possible erroneous source. The nested quantizer's exact affine interval cells determine real differences, including boundary singletons. The prepaid solution minimizes a maximum over erasures; the adaptive solution takes the maximum of the separate minima because the erasure is a known label that determines the only allowed policy branch. The resulting envelope is exact over the declared finite masks, and widths are suprema. A separate direct retained-bin and erasure oracle verifies 768 distinct masks across 24 families, each against all marked erasure possibilities. The worked contrast is synthetic and does not represent hardware costs or order timing outside this model.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
