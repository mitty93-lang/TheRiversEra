# HabitatWater two-date modeled delivery allocations
RE-HABITAT-001 | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

Compare a pair of fixed dates across the same specified fictional outage windows.
The previous threshold solved a single delivery; this extension determines the
minimum combined integer units across two dates, retains every feasible
minimum allocation, and identifies the one with least maximum modeled losses.

    python -B split_delivery.py split-example.json
    python -B -m unittest -v

For the included scenario worksheet, the minimum total is eight units and
five allocations attain it. The report includes exact scenario measures,
feasible allocation count by searched total and a deterministic loss
tie-break. Enumeration by increasing total establishes the minimum on the
bounded input grid without assuming loss monotonicity. Model input validation
and a workload cap bound enumeration. The original accounting assumptions and
license are preserved. Fictional numerical results do not establish water
quality, a safe operating reserve or suitability for a physical habitat.
