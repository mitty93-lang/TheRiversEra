# OrbitTieReserveStagger v0.1.0

**Two schedules can overlap by the same amount and require different transfer capacity.** In this exact two-site synthetic example, both sites promise to hold one reserve unit for two consecutive healthy slots after repair. Starting A's promise first costs 5 and works without any transfer. Starting B first also costs 5, but requires peak transfer one; avoiding transfer in that order costs 8. Both staggered alternatives overlap in one slot. Starting both immediately needs cost 7 at rating one or 8 at zero. Starting both later costs 5 at rating zero, despite their two-slot overlap. Starting time and orientation, rather than overlap count alone, determine the frontier.

## Inputs and reproduction

Each physical row gives mandatory A demand, locally available A generation, mandatory B demand, locally available B generation, and the healthy tie baseline. Stored energy and tie transfers are integral. The storage menu lists `[capacity,cost]` at each site. The study compares a declared menu of fixed pairs of post-repair healthy-slot start times while retaining both hold durations and reserve floors. One fixed pair must work for the no-outage branch and every declared single-block outage. The no-outage branch has no special restart obligations. A single common initial inventory finishes at exactly the same stock in every branch. Demand must be served, with free curtailment, a lossless tie, and known current but not future availability. Reserve constraints hold only at completed slot boundaries.

```sh
python -I -B tie_reserve_stagger.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

For any fixed promise, reverse-time inventory viability finds transitions that obey the current floor and remain feasible for every continuation of current observations. Intersection of continuation sets gives the nonanticipative guarantee; bounded search gives its least feasible peak tie rating. The independent forward oracle tracks an online health counter and explicitly enumerates generation and transfer choices, checking 144 exact frontiers across 576 storage choices and additional matched-generation controls.

OrbitTieReserveHold varies the duration of fixed-date promises. Here both durations are fixed while start order changes. Candidate start pairs are a declared menu, not an unconstrained optimizer for operation, and accepting later promises changes the modeled service contract. Inputs are synthetic, not observed orbital systems.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
