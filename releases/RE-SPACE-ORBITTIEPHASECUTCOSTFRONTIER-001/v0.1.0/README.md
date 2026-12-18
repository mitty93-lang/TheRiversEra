# OrbitTiePhaseCutCostFrontier v0.1.0

A legal seam can be expensive to install even if it reduces later outage readings. This extends OrbitTiePermittedPhaseCuts by assigning each legal cut a one-time installation fee. The exact result lists nondominated pairs of installation fee and worst reading bill, with a schedule for each. A null fee forbids that cut. A template count is an upper bound.

In the nested outage family, each start needs its own reading in the chosen band. The earliest physical start in the band pays its whole band sum. For a proposed peak bill, cut the phase circle at any legal opening. Each legal forward band is an edge between two cut positions; it can be used if its reading sum fits the peak. Dynamic programming finds the least installation fee by ending cut and number of used bands. The opening is paid once, not twice when the circle closes. Trying every opening covers all circular partitions. Every exact peak is an arc sum, so scanning those sums in ascending order and retaining strict improvements in installation fee captures the full nondominated frontier.

For read prices 4,4,1,1 and cut fees 1,1,1,9, at most two templates gives exact fee/peak pairs (1,10), (2,6), and (10,5). The last unit of operating improvement costs eight more installation units. The earlier equal-billing assumptions stay fixed; physical outage time does not wrap.

An independent oracle enumerates permitted cut subsets and charges each actual outage start, then compares complete nondominated sets and witnesses. Verification covers 56 synthetic profiles. This is a finite design model, not spending advice or grid qualification.

```sh
python -I -B cut_cost_frontier.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
