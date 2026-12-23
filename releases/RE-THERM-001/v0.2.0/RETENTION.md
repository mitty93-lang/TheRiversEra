# HeatBuffer illustrative retention and interval rate accounting
The Rivers Era | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

Extend the ideal HeatBuffer worksheet with explicitly supplied per-step
retention fractions and maximum accepted/delivered modeled watts.
At each interval the retained fraction of existing stock remains before
the signed requested energy is applied. Charge and delivery are capped
by the supplied rates and capacity/stock. The exact balance includes
retention losses; spill and unmet demand are reported separately.

    python -B heat_retention.py retention-example.json
    python -B -m unittest -v

The example assumes capacity 540 thermal Wh and initial stock 100 Wh.
It accepts 240, delivers 96, loses 76 through modeled retention, and
finishes at 168 Wh; spill 120 and unmet 24 Wh. Independent checks
include 64 legacy no-loss comparisons and 252 rational reference paths.
All 10 tests passed. These are assumed accounting factors, not measured
thermal properties, safe operating temperatures, hardware sizing or
installation recommendations.
