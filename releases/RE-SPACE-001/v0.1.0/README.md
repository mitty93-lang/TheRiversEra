# TetherForge v0.1.0
**The Rivers Era · Space structures · RE-SPACE-001**  
**Creator:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

TetherForge calculates how much an ideal Earth space-elevator tether must widen between the equator and geostationary altitude to support its own weight. It compares published fiber figures and accepts a custom density and tensile strength. Use it to screen material assumptions and see how a proposed maximum taper changes the required strength.

## Quick start

Download and extract the ZIP. Use Python 3.10+ on Windows, macOS or Linux. No dependencies are required.

```sh
python tether.py
python tether.py --material toray-t1100g --taper-limit 1000
python tether.py --material zylon-hm --no-rotation
python -m unittest -v
```

The default prints JSON for both presets with safety factor 2, an equatorial anchor and a top at about **35,786 km altitude**. For the rotating model, T1100G gives a top-to-base area ratio of **5.69 × 10¹⁰** and Zylon HM gives **2.05 × 10¹¹**. Both exceed the example **1,000×** screening threshold. This threshold is a selectable engineering comparison, not a standard or qualification requirement.

## Model and units

In the rotating frame, inward effective acceleration at radius (r) is `g_eff(r) = μ/r² − ω²r`. When the axial stress is constant, tension and area obey `T = σA` and `dT/dr = ρ A g_eff`. Integrating gives:

```text
log(A_top / A_base) = (ρ / σ) × [μ(1/r_base − 1/r_top) − (ω²/2)(r_top² − r_base²)]
σ = nominal ultimate strength / safety factor
```

Density is in kg/m³, tensile strength in GPa at the CLI and pascals internally, length in metres internally, and the effective potential integral in J/kg. `log10_area_ratio` gives the number of orders of magnitude, even when the linear ratio is too large for binary64. The code cross-checks the closed form against composite Simpson integration of the acceleration over the same path. `--no-rotation` sets ω to zero but retains the same geometric end point for a controlled comparison.

`--altitude-km` sets the end point between the equator and GEO. A custom material requires both `--density` and `--strength-gpa`. Set `--safety-factor`, `--taper-limit`, and `--samples` to reproduce a study. Invalid inputs exit 2. The JSON includes `required_nominal_gpa_for_taper_limit`, the minimum strength in this model for the fixed density, safety factor and taper cap.

## Interpretation

This calculation isolates ideal static axial self-weight from the equator to GEO. It does not balance the full system above GEO, size a counterweight or payload, model joints and cable-scale strength, or include wind, dynamic loads, degradation, manufacturing or orbital traffic. Manufacturer values describe fiber test material, not qualified full-scale tether allowables. The reported taper is a screening result, not a physical prototype.

See [PROVENANCE.md](PROVENANCE.md) for the exact inputs, [example-result.json](example-result.json) for the rotating result, [example-nonrotating.json](example-nonrotating.json) for the controlled comparison, and [TEST-RESULTS.txt](TEST-RESULTS.txt) for observed software checks. Source and original release data are MIT.

To rebuild the exact ZIP from the extracted source, run `python package.py ../TetherForge-v0.1.0.zip`.
