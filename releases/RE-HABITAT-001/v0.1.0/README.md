# HabitatWater v0.1.0

**The Rivers Era · Civil habitat systems · RE-HABITAT-001**  
**Creator:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

HabitatWater estimates how a crew's potable water stock responds to wastewater recovery, delayed supply, tank capacity and processor outages. It tracks volume in two tanks and exposes every gain and loss, so research teams and students can see whether an outage crosses a chosen reserve or leaves scheduled demand unserved.

## Quick start

Download and extract the ZIP. Use Python 3.10+; no third-party packages are needed.

```sh
python habitat_water.py
python habitat_water.py --outage 5:10 --sensitivity 3.5 4 .9 .98
python habitat_water.py --days 60 --crew 4 --outage 11:14 --delivery 15:25 --daily
python -m unittest -v
```

The example starts with a four-person crew, 120 L of potable water, a 30 L reserve threshold and an empty wastewater tank. Without a scheduled outage, the day-30 potable stock is 96.08 L. With recovery unavailable on days 5–10 inclusive, the day-30 stock is 70.60 L. The reserve first breaches on day 9, the minimum stock is 13.10 L, and all daily demand is served. Both model runs conserve volume at the reported precision. The four sensitivity corners reach their first reserve breach on days 9–10 and end with 28.80–80.24 L of potable water.

## Calculation

Each simulated day starts by processing up to the specified throughput from the **previous** wastewater stock if the processor is available. Recovered water and scheduled delivery enter the potable tank before the day's consumption; excess is recorded as potable overflow. Crew demand is limited to the available supply. The capture fraction sends some or all of the supplied water to the wastewater tank for subsequent processing. Losses include uncaptured consumption, brine, and overflow from both tanks. A processor outage stops treatment but leaves capture active. It does not empty the wastewater tank.

```text
Q = min(previous wastewater, processor throughput), or 0 during outage
recovery = Q × processor yield; brine = Q − recovery
supply = min(crew × demand per crew member, potable available)
capture = supply × capture fraction
previous total tank volume + deliveries
  = new total tank volume + brine + uncaptured + potable overflow + wastewater overflow
```

A reserve breach means an end-of-day potable inventory strictly below the input reserve, or day 0 if the initial stock already falls below it. The reserve threshold reports a warning; it does not block supply. A shortage means a day could not serve full demand. Shortage does not carry forward to later days. Repeat `--outage START:END` to specify inclusive intervals and `--delivery DAY:LITERS` to add incoming volume. Repeat deliveries on the same day are added.

| Input family | Options |
| --- | --- |
| Horizon and demand | `--days`, `--crew`, `--per-crew` |
| Potable tank | `--potable-capacity`, `--initial-potable`, `--reserve` |
| Wastewater tank | `--waste-capacity`, `--initial-waste` |
| Recovery system | `--capture` (0–1), `--yield-fraction` (0–1), `--throughput` (L/day), `--outage` |
| Reporting | `--daily`, `--sensitivity DEMAND_LOW DEMAND_HIGH YIELD_LOW YIELD_HIGH` |

Volumes are litres. At the precision needed for this planning example the model treats water volume as a conserved proxy for mass; it does not simulate density changes or dissolved solids. JSON writes Decimal values as strings so consumers can preserve decimal precision. The two-by-two sensitivity calculation applies four deterministic scenario combinations, not a probability distribution or a proof of a full-range worst case. Output describes a scenario, not a flight requirement or evidence that water is safe to drink.

See [provenance](PROVENANCE.md), [example report](example-report.json) and [test results](TEST-RESULTS.txt). Rebuild the archive with `python package.py ../HabitatWater-v0.1.0.zip`.
