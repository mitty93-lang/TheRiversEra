# HabitatWater provenance

**Creator:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

- [NASA: Water recovery milestone on the International Space Station](https://www.nasa.gov/missions/station/nasa-achieves-water-recovery-milestone-on-international-space-station/) reports a demonstrated system-wide recovery rate near 98% and gives approximate crew demand of one gallon per person each day for consumption, food preparation and hygiene.
- [NASA: Environmental Control and Life Support Systems](https://www.nasa.gov/reference/environmental-control-and-life-support-systems-eclss/) is an overview of the ISS water-recovery subsystem. Its general percentage and the reported milestone describe different program contexts. Neither is a calibrated component-specific yield for this model.
- [NASA Technical Reports Server: Status of ISS Water Management and Recovery](https://ntrs.nasa.gov/citations/20240005472) identifies several additional uses and compartment flows. This simplified two-tank model does not reproduce those flows or the ISS hardware.
- One US liquid gallon is 3.785411784 L. The default calculation uses one US gallon per crew member per day as an illustrative approximation, not a flight requirement.
- For the default scenario, full capture and 98% processor yield are a parameterization of 98% effective recovery in steady unconstrained flow. The NASA milestone does not imply that every litre is captured or that a single ISS component has a 98% yield. Set capture, yield, throughput and tanks independently to compare other conditions.
- The crew count, tank sizes, reserve, throughput, delivery schedule, outage, and sensitivity ranges are original demonstration assumptions. The counterfactuals are not measurements. Daily withdrawal, processing, overflow and delay are model conventions.
- No human, environment or spacecraft data are collected. No flight hardware operation, hygiene qualification, chemistry, microbiology, human factors, emergency procedures, failure distribution or flight certification is modeled. Results are scenario-planning estimates.
- Linked public source pages are not included in the ZIP. Original v0.1.0 implementation, examples and documentation retain MIT. New first-party v0.2.0 material uses LicenseRef-NULLIFY-Attribution-1.0.
