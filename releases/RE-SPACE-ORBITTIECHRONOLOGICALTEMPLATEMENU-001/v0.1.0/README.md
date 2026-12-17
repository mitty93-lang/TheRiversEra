# OrbitTieChronologicalTemplateMenu v0.1.0

A small monitoring team may want each preinstalled template tied to a contiguous band of outage start times. This makes the menu a simple set of chronological cutoffs instead of a noncontiguous lookup table. The previous OrbitTieMonitoringTemplateMenu permits arbitrary assignment of starts to templates. Here each template must handle one consecutive band, and the solver finds the exact price of that restriction.

In the same nested family, every possible outage start has a pair of histories whose first distinction is a paid marker at that slot. The chosen template must therefore arm that starting slot. The earliest down history in a band pays for every armed start in the band until the common ending. Removing unused slots cannot hurt. Thus the objective is to split the chronological list of positive prices into K intervals with the smallest possible maximum interval sum.

At a proposed cost ceiling, greedily extend the current band until the next price would exceed the ceiling. The greedy first band ends at least as late as the first band of any feasible partition. By induction the same holds after each successive band: starting no earlier cannot make it harder to cover the remaining tail with the same number of bands. Thus the greedy count is the smallest possible number of bands under that ceiling. Integer binary search finds the exact optimum; optional subdivisions give exactly K nonempty bands without increasing the cost.

With prices 4,4,1,1 and two templates, the contiguous optimum is 6, while the unrestricted optimum is 5 by assigning one 4 and one 1 to each template. Reordering the same prices to 4,1,4,1 makes the contiguous optimum 5. This is an order cost, not a change in prices or event counts. An independent oracle enumerates all cut sets for 56 generated price profiles and replays every returned monitoring policy against literal checkpoint histories. Synthetic nested outages only, no real equipment claim.

```sh
python -I -B chronological_menu.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
