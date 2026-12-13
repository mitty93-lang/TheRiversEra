# ShadeYield v0.1.0

**The Rivers Era | Passive building geometry | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC**

Compare the direct solar heat gain through a vertical window with and without a horizontal rectangular overhang. Enter the site, an offset-aware clock time, facade orientation, window and overhang dimensions, and a direct-normal irradiance (DNI) value. ShadeYield returns a solar position, the physically shaded fraction of glazing, and the projected direct-beam heat gain in watts. Python 3.10+, standard library only.

## Quick start

```sh
python shade_yield.py --time 2003-10-17T12:30:30-07:00 --lat 39.742476 --lon -105.1786 --facade 180 --width 2 --height 1.5 --depth .6 --side-margin .3 --gap .15 --dni 800
python -m unittest -q
```

The example yields 24.79% glazing shade, about 978 W of bare direct heat gain and 735 W with the overhang. The irradiance and window geometry are declared example inputs, not measured building data. See [reference JSON](EXAMPLE-RESULT.json).

Latitude is north-positive and longitude east-positive. Facade and solar azimuths are degrees clockwise from north. Width, height, overhang depth, gap above window, and equal side margins are meters. DNI is W/m² perpendicular to the sunbeam. `--shgc` defaults to 0.55 and is applied as a constant heat gain fraction. `--gap` and `--side-margin` default to zero.

## How the model works

A sun ray starting at a point in the window intersects the overhang plane only if the solar vector points up and in front of the facade. At each window height, ray projection gives an outward distance and lateral shift at that plane. At heights where the outward distance is within overhang depth, ShadeYield integrates the overlap between the window and the projected overhang span exactly as a piecewise linear function. Finite width matters when the sun is oblique: a ray can pass beside the overhang. Unshaded direct heat gain is DNI × facade incidence cosine × window area × SHGC. The shaded estimate multiplies that gain by the unshaded area fraction.

ShadeYield uses the [NOAA general solar position equations](https://www.gml.noaa.gov/grad/solcalc/solareqns.PDF) in UTC and computes geometric solar position without refraction. In the [NREL SPA report’s Appendix A.5](https://docs.nlr.gov/docs/fy08osti/34302.pdf) Golden, Colorado example, published zenith is 50.11162° and azimuth is 194.34024°. This model returns zenith 49.90213° and azimuth 194.47719°. The absolute differences are 0.20949° and 0.13695° respectively. NREL’s zenith includes atmospheric refraction, and one reference check does not establish accuracy across dates, locations, or at the horizon. A separate 160,000-ray grid test independently checks the finite-width area result in an oblique scenario. [DOE's passive solar home design guide](https://www.energy.gov/sites/default/files/2021-08/ES-Passive%20Solar%20design_081321.pdf) explains the building use case for seasonal overhangs.

## Scope

This idealized model estimates one instant. It does not predict utility bills, annual energy or HVAC performance. It excludes diffuse and reflected radiation, nearby objects, seasonal weather, angle-dependent SHGC, and atmospheric refraction. It is not a certified building or structural design tool. Use a site-specific hourly irradiance file and validated building model for design decisions.

Original code is MIT licensed.

From this folder, rebuild the release archive with `python package.py ../ShadeYield-v0.1.0.zip`.
