# UniformTailPuncturedStatusPrecision v0.1.0

**Losing one marked status digit raises the minimum message from five bits to six.** In the matched calibrated-mixture fixture, width 5/128 at precision budget 9 or 10 needs five bits if one status bit may be incorrect. Allow one additional erased digit, with its position known on receipt, and exactly six bits are necessary. Budget 8 is impossible even with true status; budget 11 reaches the target without a message. This is a synthetic coding and decision result, not a tested communications link.

The purchase sees a status word before any measurement values. On delivery the estimator sees the actual missing source. One marked erased status position and one changed surviving status bit are independent of the previously declared unmarked wrong measurement-source batch. Exact widths are calculated over the same calibrated mixture, nested floor grids and source groups. One declared nonrefundable price per precision slot is used; a charged absent slot has no measurement effect.

```sh
python -I -B punctured_status_precision.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

At budgets 9 and 10 no purchase serves two distinct missing-source cases. Therefore four status codes must still distinguish those cases after deletion of any one fixed coordinate and any one surviving flip. A five-bit candidate becomes a four-bit word after deletion, so four disjoint radius-one sets would need 20 words but there are only 16. The shorter lengths are excluded by the same counting argument. Six-bit words 000000, 111100, 110011 and 001111 are pairwise at distance at least four; removing one bit leaves distance at least three. No-loss can share the first code in this fixture, since its purchase is compatible with that missing-source case. Exhaustive canonical column search verifies the general finite receiver condition even when compatible status purchases cannot be represented by full decoding. A separate exact rational interval oracle verifies 160 mask/status widths and checks every allowed delivered word in the explicit construction at each matched budget. The original five-bit no-erasure baseline is retained as a control. No physical or operational claims.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
