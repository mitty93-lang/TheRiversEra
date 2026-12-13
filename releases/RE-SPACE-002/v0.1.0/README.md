# SunLedger v0.1.0

## About

An offline calculator for the solar energy delivered by phased collectors in the same idealized circular Earth orbit. It answers how long each collector is shaded, whether staggered phases keep a shared constant load powered, and how hotter or cooler panels affect the result.

By Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT-licensed Python source; no external runtime packages or network calls.

## Quick start

Python 3.10 or later:

```sh
python sunledger.py example.json
python -m unittest -v
```

The example places two 4 m² collectors 180° apart in a 400 km circular orbit at beta 0°. Each collector is shaded for about 36.11 minutes of the 92.56-minute orbit and is sunlit for 60.99%. At 45 °C panel temperature, the fleet generates about 2,827.42 Wh and meets the 500 W example load during all phases of the model. Put both collectors at the same phase to see the modeled load outage.

## Inputs and results

- `altitude` and `altitude_unit`: altitude above the modeled Earth surface, in meters (`m`) or kilometers (`km`); supported range 150–100,000 km.
- `beta_deg`: angle in degrees from the orbit plane to the direction of the Sun; −90 through 90. `solar_distance_au` sets inverse-square irradiance scaling relative to the NASA reference at 1 AU.
- `demand_w`: the shared load in watts. `thermal_delta_c`: temperature offset for the cooler and warmer cases, relative to each collector’s nominal temperature.
- Each collector has a unique `id`, active `area_m2`, solar-panel `incidence_deg`, initial orbital `phase_deg` measured from the anti-sun direction, and panel `efficiency_ref` measured at `reference_temp_c`. `temp_coefficient_per_c` is a relative efficiency change per degree Celsius, and `nominal_temp_c` is an operator-supplied panel temperature.
- Read the eclipse and period fields first. Each thermal scenario reports energy per orbit in watt-hours, time-averaged and minimum power in watts, fraction of time the load is met, and estimated energy deficit without storage. Exit 2 indicates invalid input.

## Model and verification

Kepler period uses a spherical equatorial Earth radius and the JPL DE440 Earth gravitational parameter. In the parallel-ray cylindrical Earth shadow, the anti-sun component of the satellite's circular radius is proportional to `cos(beta) cos(theta)`; entry and exit are solving for the radius component transverse to that direction equal to Earth’s radius. The eclipse half-angle is `acos(sqrt(1-(R/r)^2)/cos(beta))` for `abs(sin(beta)) < R/r`, and zero otherwise. The fleet uses exact intervals split at shadow boundaries, with one stated incident angle and temperature per collector per scenario. Conversion efficiency is linearly adjusted relative to reference and clipped to [0,1].

Numerical checks include the ~0.61 sunlit fraction shown for the NASA 408 km beta-0 chart, dimensional equivalence between meters and kilometers, independently sampled 3-D shadow geometry and load integration, thermal monotonicity, phase-staggered solar coverage, and actual CLI output.

This is a design-space calculation for an idealized common circular orbit. It does not model penumbra, Sun motion during the orbit, eccentricity, Earth oblateness, communications, battery storage, spacecraft thermal equilibrium, pointing changes, transfer losses, or a real orbit state. “Shared load” assumes instantaneous pooling without transfer losses and is not a transmission link design.

## Primary sources

- [NASA Earth Fact Sheet](https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfact.html), equatorial radius and reference solar irradiance.
- [NASA/JPL Astrodynamic Parameters](https://ssd.jpl.nasa.gov/astro_par.html), Earth gravitational parameter 398600.435507 km³/s².
- [NASA Introduction to Orbital Mechanics charts, fraction of orbit spent in sunlight/eclipse](https://ntrs.nasa.gov/api/citations/20205004141/downloads/Introduction%20to%20Orbitalaft%20Engineers%20CHARTS%20REV%20A.pdf?attachment=true#page=139), independent visual cross-check at 408 km. The published graph is read to two significant figures.
