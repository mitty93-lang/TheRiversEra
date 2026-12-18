# OrbitTieJointPriceProfiles v0.1.0

High monitoring prices may occur at different phases under different operating conditions. When the high prices cannot occur together, independently choosing the largest price at every phase can exaggerate the needed budget. This release compares the exact worst reading bill over a declared menu of joint price profiles with the exact bill under their coordinatewise maximum. Both calculations choose one common set of phase cuts before learning prices, with the same allowed cuts and template count.

In the nested outage model, the worst actual bill in any one band and scenario is the sum of all its reading prices. Earlier outage starts include all later armed slots and pay the full sum. Give each candidate band the maximum of its sum across the stated scenarios. The robust objective is the largest such band cost: the maximum over bands and price scenarios can be taken in either order. To optimize, open the ring at every legal cut and use dynamic programming for the smallest possible maximum band cost at each endpoint and template count. This does not optimize different schedules after the scenario is revealed.

In the worked case the price profiles are (5,1,5,1) and (1,5,1,5), with two templates. The common-schedule optimum is six. Using the rectangular envelope (5,5,5,5) instead yields ten. The envelope allows high prices that never jointly occur in the specified support. It is a valid upper bound, not a measured cost reduction or an instruction to discard plausible scenarios.

The independent oracle enumerates legal cut sets and bills every actual outage start for every scenario; 64 synthetic menus are checked. This is exact finite design under stipulated joint support. The release does not estimate price probabilities or validate equipment.

```sh
python -I -B joint_prices.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
