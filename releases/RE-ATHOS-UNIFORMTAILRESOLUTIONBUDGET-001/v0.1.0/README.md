# UniformTailResolutionBudget v0.1.0

**Two well-placed fine readings match five fine readings.** Five declared tail-frequency probes share a fixed zero-origin grid. Coarse readings have step 1/8 and fine readings step 1/32; at most one received code is wrong, with its position unknown. One precision upgrade cannot improve the worked width of 5/96. With two upgrades, the best exact expected-excess width drops to 5/128, the same as upgrading all five. Choosing the two probes with greatest absolute raw sensitivity leaves the width unchanged at 5/96. The successful fine-slot pairs are (0,1), (0,3), and (1,3), using zero-based slots.

## Reproduction and scope

The fixed four-component calibrated mixture has unit uniform supports [0,1], [1,2], [2,3], [3,4], with weights `1/4 + x(1,-3,3,-1)/12`, `x ∈ [-1,1]`. The target is expected excess over 3/2. Tail probability is affine in x. Each upgrade costs one declared unit; this is an exact resource-allocation model, not a claim about energy, communication or hardware cost. The origin is fixed, unlike UniformTailQuantizedProbe. No analog drift or ordinary noise is modeled.

```sh
python -I -B resolution_budget.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

## Why the frontier is exact

A shared integer coarse/fine ratio makes the coarse floor code exactly the fine code divided by that ratio and rounded down, including negative indices. Partition the mixture interval at all fine-bin cuts, treating every cut as a singleton and every gap as open. For two cells, coarse code mismatches already count. Upgrading any position that differs only in fine codes adds one mismatch; no upgrade removes a mismatch. Two laws can share a report with at most one wrong code per law exactly when at most two coordinates differ. Thus each cell pair reduces to a baseline mismatch count and a mask of upgrades that would count additionally. The largest objective difference still possible under a mask is computed from the pair's closure boundaries; it is a supremum, not always attained. Grouping equal count and mask by their largest span is lossless. All admissible masks are checked exactly. The optimum for exactly k fine slots is also the optimum for at most k because upgrades preserve earlier distinctions.

The independent oracle does not use fine-cell masks: it enumerates common received bin labels on retained positions and solves their affine interval constraints, checking all 1,536 masks over 48 synthetic families. Total sensitivity, error correction and budget effects are distinct from physical qualification.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
