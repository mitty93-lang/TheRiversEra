# HeatBuffer v0.1.0

**Creator:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. **License:** MIT.

Size an idealized phase-change store against a known 24-hour heat-power schedule. The tool reports capacity components, useful delivery, energy that cannot enter a full store, demand that cannot be served, the end-of-day state, and the energy balance. It does not predict the load from outside temperature, operate physical systems, or certify a design.

## Quickstart

Use Python 3.8 or later; no additional packages are needed.

```sh
python heatbuffer.py example-material.json example-day.csv
python -m unittest discover -v
```

The illustrative 10 kg profile stores **540 Wh**: 20 Wh before melting, 500 Wh during melting and 20 Wh afterward. The example offers 720 Wh during charging and calls for 600 Wh of heat delivery. It accepts and delivers 540 Wh, spills 180 Wh, and leaves 60 Wh of demand unmet. The store starts and ends empty, with 0 Wh balance residual. The model does not equate a store's thermal Wh with electricity: heater efficiency, heat pump performance and auxiliary equipment are outside this calculation.

## Inputs, units and assumptions

### Material JSON

| Key | Unit | Meaning |
|---|---|---|
| `mass_kg` | kg | Effective mass of the active storage material |
| `min_c` | °C | Lower store limit and the zero-enthalpy reference |
| `transition_c` | °C | Fixed melting/freezing point; strictly between the limits |
| `max_c` | °C | Upper store limit |
| `solid_cp_j_kg_k`, `liquid_cp_j_kg_k` | J/(kg·K) | Constant specific heat below/above transition |
| `latent_j_kg` | J/kg | Latent heat; use zero to assess sensible-only capacity |

Use UTF-8 JSON; unknown, missing or repeated fields are rejected. The solver assumes one homogeneous store, local equilibrium, a single isothermal transition with no hysteresis or supercooling, constant heat capacities, and perfect heat access within each interval. During the phase change, temperature stays fixed and the modeled liquid fraction varies from 0 to 1. If latent heat is zero, the transition is just the boundary between two heat capacities. All profile values are supplied by the user; the illustrative material is not a product specification.

### Daily schedule

Provide UTF-8 CSV with header `minutes,net_w`. Rows are consecutive, nonempty intervals and must total exactly 1,440 minutes. Start time is minute 0; overnight periods are ordinary rows. Positive watts ask the store to take in heat, negative watts request heat delivery and zero watts idle. The schedule does not simultaneously represent charging and discharging, or model summer chilled-storage sign conventions. Supply `--initial-wh` to start with known stored enthalpy above `min_c`; default 0.

## Conservation model and interpretation

Capacity is `mass × (cp_solid × (transition−min) + latent + cp_liquid × (max−transition)) / 3600`. Each requested interval energy is `net_w × minutes / 60`. The next stored energy is the sum of the previous and requested energy clipped to 0 and capacity.

- Charge not accepted is `spill_wh`; discharge not delivered is `unmet_wh`.
- The energy balance is `final − initial − accepted_charge + delivered`. Small floating-point residuals are numerical rounding.
- The first and final states are explicit. A typical day is not an automatic daily steady cycle; carry forward the final state if modeling another day.

This is a theoretical capacity screen. It omits heat leakage, thermal gradients, exchanger effectiveness and rate limits, material degradation, containment, installation conditions and controls. It demonstrates material and load assumptions, not whether a real system will reach the same temperatures or meet codes. For research context, see [Provenance](PROVENANCE.md).

## Verification and packaging

Run the quickstart and compare stdout with `example-report.json`. Rebuild the source archive with `python package.py ../HeatBuffer-v0.1.0.zip`; its printed SHA-256 is reproducible for identical source. The archive contains the source, packer, MIT license, docs, example inputs and output, and offline tests.
