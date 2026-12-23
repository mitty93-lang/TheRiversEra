# HabitatWater
**RE-HABITAT-001 | Civil habitat systems | Verified conservation simulation**

HabitatWater helps a civil habitat research team compare daily water storage, recovery and delivery assumptions. A simulation reports when a chosen reserve is first crossed, when demand first goes unserved, and how much volume is lost in overflow, brine, or uncaptured use. Every result traces back to two explicit tank balances.

## An outage can cross reserve without causing shortage

In the published four-crew, 30-day scenario, a six-day recovery outage drops the 30 L reserve below target on day 9. The lowest potable stock is 13.10 L and daily demand is still served. By day 30 the potable tank holds 70.60 L, compared with 96.08 L without the outage.

| Scenario | First reserve breach | End potable | Unserved demand |
| --- | ---: | ---: | ---: |
| No outage | None | 96.08 L | 0 L |
| Recovery outage on days 5–10 | Day 9 | 70.60 L | 0 L |

The documented NASA figures inform the demonstration inputs. Tank sizes, timing, processor throughput and the reserve are explicit illustrative choices, not ISS data or flight requirements.

## Releases

- [v0.1.0](../../releases/RE-HABITAT-001/v0.1.0/README.md): offline Python CLI, daily conservation ledger, outage and resupply schedules, and two-parameter deterministic sensitivity.
- [Scenario report](../../releases/RE-HABITAT-001/v0.1.0/example-report.json) · [Sources and assumptions](../../releases/RE-HABITAT-001/v0.1.0/PROVENANCE.md) · [Test results](../../releases/RE-HABITAT-001/v0.1.0/TEST-RESULTS.txt)

**Creator:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.


[Version page](../../releases/RE-HABITAT-001/v0.1.0/README.md) · [Programme directory](../../README.md)

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

[Download HabitatWater v0.1.0 ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/4a3c8bcb788df4345b41780250220c14aa28ed9a/releases/RE-HABITAT-001/HabitatWater-v0.1.0.zip) · SHA-256 `b3a2ece946cb5189bcc78f84090b4e1180a88eecbfa664b77c0582f41eb9cdce`.


## HabitatWater Workbook v0.2.0

[Complete workbook documentation](../../releases/RE-HABITAT-001/v0.2.0/README.md) · [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/e5f01cd36a451f1ea697137dd631f165db7ef713/releases/RE-HABITAT-001/HabitatWater-Workbook-v0.2.0.zip). Six native educational numerical workflows, exact decimal outputs, exact replay, and 25 independent tests. The original v0.1.0 remains available. SHA-256 `560cf351987e91508a7650982d559e7a7fa203f6f02b4daff4b2aa3e109995a0`.
