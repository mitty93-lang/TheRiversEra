# OutageDocket

Find the smallest initial potable fill, on a chosen volume grid, that stays above reserve and serves all demand regardless of which day a single contiguous recycling-processor outage begins. The report shows the minimum and its limiting scenario for each outage placement, or identifies an infeasible grid. It directly runs the unchanged HabitatWater dual-tank model, including spills, capture, yield, delivery timing and processing limits. Unlike the fixed-inflow TankMargin worksheet, it recomputes available water under each outage while holding tank sizes fixed.

Use `python -I -B outagedocket.py EXAMPLE.json`. The configuration uses HabitatWater liters and liters/day; deliveries are [day, liters]. Larger starting fill cannot decrease supplied demand or ending potable or wastewater volume: the monotone potable and wastewater operations are saturating additions, fixed demands and a drain limited by current stock. Therefore a passing grid fill has only passing larger fills, and a search is exact on the chosen grid. A miss on a nondividing grid does not establish failure at off-grid full capacity; that endpoint is reported separately.

This is a deterministic planning scenario, not a physical or potable water safety certification. It excludes multiple outages, uncertain operating schedules and microbial treatment.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
