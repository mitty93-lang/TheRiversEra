# UniformTailGroupResolution v0.1.0

Two measurements can share the same calibration source. If that source gives an unmarked wrong batch, refining both readings may offer less protection than refining readings drawn from separate sources. In the synthetic example, a target expected-excess ambiguity width of 5/128 costs 5 when a bad batch can cover only one slot. If the first two readings can fail together, the identical target costs 8 under the same price menu and quantizer. Even refining every reading cannot recover the singleton-fault model's best width of 5/192.

## Model and commands

The mixture and tail/excess target use the four uniform supports and moment-stable one-dimensional family from UniformTailQuantizedProbe. Fixed origin, coarse resolution and integer refinement ratio define nested floor bins. Each declared group is a set of slots whose reported codes may be replaced arbitrarily as a batch; at most one group is wrong for a candidate law, and its identity is not recorded. Groups may overlap. This is synthetic bounded measurement ambiguity, not a claim about hardware faults. Finite positive integer upgrade costs are declared per slot.

```sh
python -I -B group_resolution.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Two honest code vectors are compatible with a common report exactly when their mismatch support fits the union of two allowed groups (including the empty group). Necessity follows because coordinates outside both groups must agree. For sufficiency, at each mismatched coordinate pick an unchanged code for the side not replacing it; if both could replace it, pick either. The production solver forms exact affine fine-bin cells, including singleton boundaries, and records both the immutable coarse mismatch mask and additional differences unlocked by upgrades. Compatibility then depends on the two-group cover, not just how many slots differ. A cell-pair objective uses closure boundaries to obtain a supremum without claiming a boundary is attained. All allocations and nondominated cost-width points are enumerated.

The independent verifier chooses paired possible failure groups, directly constrains every remaining shared code with affine inequalities, and enumerates all price masks without reusing the production cell algorithm. Runs cover 48 families and 1,536 exact full-mask decisions. The singleton case recovers the old one-bad-reading model as a control; shared measurement groups and nonuniform upgrade costs are the extension.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
