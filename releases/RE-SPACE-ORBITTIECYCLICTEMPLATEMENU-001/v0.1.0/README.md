# OrbitTieCyclicTemplateMenu v0.1.0

A monitoring template may describe a band of phases on a repeating clock. If the phase seam is arbitrary, forcing all template bands to stop there can cost more. This extends OrbitTieChronologicalTemplateMenu from a line of start labels to a circle of phase labels. Actual outage bills still follow physical chronological time: the first down slot of an outage is its smallest calendar index, and a band that crosses the labeling seam does not make time run backwards.

As in the nested-outage model, a template must arm every start assigned to it and need not arm unrelated slots. Because all outages share their end, the earliest actual start in a group pays the whole group sum. Thus the exact objective is to split the circular sequence of prices into at most K contiguous arcs while minimizing the largest sum. Any circular partition can be opened at one of its boundaries to give a linear partition with the same costs. Conversely a linear partition after any rotation closes back to a valid circular partition. Trying every rotation and running the exact earlier linear solver therefore finds the circular optimum. The all-in-one menu is handled by the same argument with an arbitrary seam.

For prices 4, 4, 1, 1 and two templates, a fixed straight seam costs six. Circular arcs [1,2] and [3,0] each cost five. Allowing the phase label seam to move recovers the unrestricted cost here, but this example is not a general circular-versus-unrestricted equality claim.

An independent oracle enumerates circular boundary subsets directly and replays every returned policy on literal nested histories across 56 generated price profiles. The packaged linear implementation is carried byte-for-byte from its immutable predecessor. The result is exact for this synthetic nested family, not a claim about outages crossing physical cycles or deployed controllers.

```sh
python -I -B cyclic_menu.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
