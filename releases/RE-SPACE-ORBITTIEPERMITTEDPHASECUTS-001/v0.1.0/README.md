# OrbitTiePermittedPhaseCuts v0.1.0

A circular monitoring menu lets a template band cross the arbitrary phase-label seam. But real operating rules can allow changes only at selected labels. This extension of OrbitTieCyclicTemplateMenu finds exactly how much that restriction costs, using the same actual-reading charges on nested outage histories. It chooses only from declared legal cuts. Time itself does not wrap; only phase labels do.

Between successive permitted cuts, the phases form an indivisible atom, because no legal schedule boundary can split it. Aggregate the reading prices within each atom. The earliest physical outage start in any assigned band pays the full sum of arm prices, so minimizing the worst actual bill is equivalent to a circular partition of those atomic prices. A feasible circular partition can be opened at one of its permitted boundaries. For each opening and a trial cap, greedily taking the longest affordable prefix gives the fewest bands. Binary search over integer caps then finds the exact bound. Subdividing a band at an unused legal cut does not increase the maximum.

For prices 4,4,1,1 and two templates, allowing all cuts gives cost five. If the cut before phase 3 is forbidden, the exact cost rises to six. No price, outage history, or billing rule is changed. The independent check enumerates all legal cut sets on 64 generated profiles and replays actual monitored histories at every checkpoint. The fixture assumes nested outages with a common end and stipulated prices; it does not model deployed operations.

```sh
python -I -B permitted_cuts.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
