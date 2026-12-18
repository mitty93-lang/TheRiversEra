# UniformTailAsymmetricTagCost v0.1.0

A short binary tag need not be cheap if its two symbols have different transmission costs. UniformTailPrefixTagCost optimized expected bit length by grouping failure states under a worst-shortlist cap. Here every 0 and 1 has its own positive cost, and the design minimizes expected symbol cost rather than bit count.

The receiver observes the shortened chunks and a reliable tag, not the exact failure state. A prospective tag group is admissible when every receipt's union of plausible original words stays within the required cap. At a prefix-tree node, either make the current state subset a leaf if admissible, or divide it into two nonempty subsets and assign them to the two outgoing symbols. The split pays the 0 cost times the left state's total weight and the 1 cost times the right state's total weight, plus their exact recursive continuation costs. The children are ordered because costs can differ. Trying all ordered subset splits finds the true optimum; no equal-cost Huffman assumption is used. For full reporting, permit only singleton leaves.

In the synthetic worked case, the symbol costs are 1 and 3, the layout weights are 8,1,1,1 and the hard worst shortlist is three. The optimum expected symbol cost is 13/11. Different tag payloads can have equal bit length yet different weighted cost. The result concerns a reliable auxiliary prefix tag and does not estimate physical airtime or reliability without a supplied cost model.

An independent reference builds inverse receipts, exhausts labeled partitions, then tries all ordered binary tree splits; it checks 48 parameter profiles and returned prefix validity. Original MIT block-channel engine is retained unchanged.

```sh
python -I -B asymmetric_tag.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
