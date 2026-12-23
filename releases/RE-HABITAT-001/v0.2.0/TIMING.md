# HabitatWater joint outage and resupply timing envelope
The Rivers Era | RE-HABITAT-001 | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

The published HabitatWater daily two-tank balance can evaluate a specific
outage and delivery schedule. This worksheet evaluates a finite grid of
possible starts for one assumed recovery outage and delivery days for a
fixed assumed resupply. Every combination runs the original daily
balance, retaining witness timing for the worst and best outcomes.

    python -B timing_envelope.py timing-example.json

The example uses the earlier four-crew, 30-day fictional model, a six-day
outage with six permissible starts, and six permissible days for a
20-liter delivery. Across those 36 combinations, 29 cross the modeled
reserve and none leave modeled demand unserved. Minimum modeled supply
stock over the scenarios ranges from 8.55747707904 L to 49.150117184 L.
End stock ranges from 27.04331236544 L to 105.44331236544 L. The report
retains all timing witnesses. These numbers compare the supplied model
parameters; they do not establish the suitability of water, treatment,
life-support system performance, physical reserves, or safety.

The input accepts existing Config fields except user supplies the outage
and delivery timing explicitly in this worksheet. Days are one-based
and unique within each list, with explicit bounded horizon and scenario
workload. Replaying the canonical conservation model across every
combination avoids assumptions about which outage/delivery ordering is
worst. Independent rational forward recurrence matched 1,440 distinct
fictional scenarios on both tanks' reported supply summaries, first
breach/shortage and total losses. All 14 native tests passed.

    python -B -m unittest -v

The original MIT terms continue to apply to historically published
source. New first-party additions carry the complete approved NULLIFY
Attribution License 1.0; citations and earlier provenance are retained.
