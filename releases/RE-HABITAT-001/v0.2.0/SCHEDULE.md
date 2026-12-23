# HabitatWater bounded multi-date delivery allocations
RE-HABITAT-001 | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

Extend the original fictional two-reservoir accounting by comparing two to
four specified delivery dates with per-date integer quantity bounds, across
explicit scenarios that can contain several outage intervals. Enumerate
bounded allocations by increasing total quantity and retain every minimum
allocation satisfying all supplied numerical criteria. The tie-break
minimizes worst modeled losses. This is a finite exact-decimal accounting
comparison, not a physical design or water safety recommendation.

    python -B delivery_schedule.py schedule-example.json
    python -B -m unittest -v test_delivery_schedule test_split_delivery

Sample three-date allocation has eight minimum units and 25 feasible
minimum allocations, checked over 825 modeled paths. Independent rational
enumeration checked 1,536 paths and the prior two-date test checked 1,767.
Five tests passed. The program restricts the horizon, scenario list,
allocation counts and total workload. Private checkpoint; parent SHA-256 f7a0764e0b4a37be80815fd832b355636617b0c2a17dd6b9d6e41fa8e0e2b1a8.
