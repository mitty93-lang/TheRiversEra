# EclipseBuffer v0.1.0

Turns a periodic SunLedger-style collection trace into a reproducible storage feasibility result. Feed consecutive constant segments as [duration in seconds, net available generation in watts before loads]. Input also names physical capacity and protected reserve in joules, bus-side charge and discharge power limits in watts, and charge/discharge efficiencies as fractions. Run:

    python -I -B eclipsebuffer.py EXAMPLE.json

The output gives the greatest sustained load on a 1 mW grid, the next infeasible grid point, an optional trial load assessment, and an exact periodic storage dispatch. Storage states are measured above protected reserve. The energy ledger shows interval losses and curtailed energy. The solver bounds consumption by inverter power and transforms bus surpluses and deficits to their storage-side equivalents, then applies the CyclicReserve circular-deficit bound to the capped trace. It checks energy conservation on every reconstructed interval. It assumes constant power within each input segment, a repeatable orbit and fixed efficiencies. It is not flight certification, battery sizing advice or an operational controller.

NASA historically described approximately 55 minutes sunlight and 35 minutes eclipse for ISS planning ([NASA technical report 20050192330](https://ntrs.nasa.gov/citations/20050192330)). The timing is the authentic reference; the 1200 W source, 600/800 W rates, 90% efficiencies and storage parameters are illustrative assumptions, not ISS telemetry or specifications. The independent limit in this fixture is the surplus-to-eclipse balance. Exact ideal-lossless wrap and saturation cases and independent integer state enumeration support the method. INVALID.json demonstrates rejection of zero efficiency.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.

## Classroom Cycle Workbook v0.2.0 (standalone)

A separate abstract token ledger inspired by finite-cycle bookkeeping. Exact signed prefix values, declared mathematical bounds and return-to-start flags; no optimization, historical executable, physical units or operational settings. [Complete guide and quickstart](../../releases/RE-SPACE-STORAGE-001/v0.2.0/README.md) · [Immutable classroom ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/ad47e3240baa582327d421ee84361f32276328b8/releases/RE-SPACE-STORAGE-001/EclipseBuffer-Classroom-Cycle-Workbook-v0.2.0.zip) · [Independent receipt](../../publication/RE-SPACE-STORAGE-001-v0.2.0.json). Four native tests plus 243 independent symbolic examples passed. SHA-256 `aeb6c7505749adb9fc1f5471632186902d3e4c4580a299085202e4cf59e0f1a6`. The separately preserved v0.1.0 artifact is unchanged; this edition takes conceptual lineage only.
